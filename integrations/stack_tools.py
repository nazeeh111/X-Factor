"""Download selected, self-contained project skills from a pinned Stack+ revision."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import stat
import subprocess
from tempfile import TemporaryDirectory

from integrations import adapter_io

SOURCE = "https://github.com/nazeeh111/Stack-Plus.git"
REVISION = "916dc8aef8dc22c964789464f2e0db45f5c01795"
CHOICES = {
    "creative-reframing": "Find a fresh approach when an idea stalls",
    "repository-docs": "Look up documentation for an unfamiliar public repository",
    "repo-presentation": "Make a repository easier to understand and use",
}

# Git tree identities for the complete addons/ directories at REVISION.
TREES = {
    "creative-reframing": "9514984bca8d0ebf0863df6754e38b2e4486d8b7",
    "repository-docs": "99c3d88660566b71339ddafcd0f7d4313aeb3536",
    "repo-presentation": "bd6f67ca51ebdb1558b9c2294b1a9426e574f918",
}


def git_id(kind, data):
    header = kind + b" " + str(len(data)).encode() + b"\0"
    return hashlib.sha1(header + data).digest()


def tree_id(directory, depth=0):
    """Recognize the pinned files offline without following links or running Git."""
    entries = []
    if depth > 8:
        raise ValueError(f"Unexpected directory depth in {directory}.")
    for path in directory.iterdir():
        mode = path.lstat().st_mode
        name = os.fsencode(path.name)
        if stat.S_ISDIR(mode):
            entries.append((name + b"/", b"40000", name, tree_id(path, depth + 1)))
        elif stat.S_ISREG(mode) and not mode & 0o111 and path.stat().st_size < 1024 * 1024:
            entries.append((name, b"100644", name, git_id(b"blob", path.read_bytes())))
        else:
            raise ValueError(f"Unexpected file in Stack+ skill: {path}.")
    body = b"".join(mode + b" " + name + b"\0" + oid for _, mode, name, oid in sorted(entries))
    return git_id(b"tree", body)


def git(cwd, *args):
    # A calling Git hook can export paths to its own repository and index.
    inherited_paths = {
        "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_SHALLOW_FILE",
        "GIT_QUARANTINE_PATH", "GIT_NAMESPACE", "GIT_GRAFT_FILE", "GIT_REPLACE_REF_BASE",
        "GIT_IMPLICIT_WORK_TREE", "GIT_PREFIX",
    }
    env = {key: value for key, value in os.environ.items() if key not in inherited_paths}
    try:
        result, _, _ = adapter_io.exchange(
            ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.autocrlf=false", *args], b"",
            cwd=cwd, env={**env, "GIT_TERMINAL_PROMPT": "0", "GIT_NO_REPLACE_OBJECTS": "1"},
            stderr=subprocess.DEVNULL, limit=0, timeout=90,
        )
    except subprocess.TimeoutExpired as error:
        raise ValueError("Timed out downloading the selected Stack+ skills.") from error
    if result.returncode:
        # A credential helper or a local mirror can include private URLs in stderr.
        raise ValueError(f"Git could not {args[0]} the pinned Stack+ skills. Check access to the repository.")


def install(project, skills_dir, names):
    """Called under setup's project lock. Return the selected project-relative paths."""
    names = list(dict.fromkeys(names))
    if not names:
        return []
    if any(name not in CHOICES for name in names):
        raise ValueError("Choose a listed Stack+ skill.")
    relative = Path(skills_dir)
    if not str(skills_dir) or relative.is_absolute() or ".." in relative.parts:
        raise ValueError("The skills directory must be project-relative with no '..' components.")
    parent = Path(project)
    for part in relative.parts:
        parent /= part
        parent.mkdir(exist_ok=True)
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError(f"{parent} must be a local directory.")

    needed = []
    for name in names:
        path = parent / name
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            needed.append(name)
            continue
        if not stat.S_ISDIR(mode) or tree_id(path).hex() != TREES[name]:
            raise ValueError(f"A different entry already occupies {path}.")

    if needed:
        with TemporaryDirectory(prefix=".stackplus-", dir=parent) as stage:
            git(stage, "init", "--quiet", "--template=")
            git(stage, "remote", "add", "origin", SOURCE)
            git(stage, "fetch", "--quiet", "--no-tags", "--depth=1", "--filter=blob:none", "origin", REVISION)
            git(stage, "restore", "--source", REVISION, "--worktree", "--", *(f"addons/{name}" for name in needed))
            for name in needed:
                if tree_id(Path(stage, "addons", name)).hex() != TREES[name]:
                    raise ValueError(f"Downloaded {name} differs from the pinned Stack+ files.")
            for name in needed:
                destination = parent / name
                if destination.exists() or destination.is_symlink():
                    raise ValueError(f"Another entry now occupies {destination}.")
                Path(stage, "addons", name).rename(destination)
    return [str(relative / name) for name in names]

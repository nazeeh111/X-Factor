#!/usr/bin/env python3
"""Register a trusted X Factor checkout and save defaults for one project."""

from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import stat
import sys
from tempfile import NamedTemporaryFile

ENGINE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ENGINE))

from integrations import involvement, learning

SKILL = Path(".agents", "skills", "x-factor")
HOST_SKILLS = {"codex": SKILL, "opencode": SKILL, "claude-code": Path(".claude", "skills", "x-factor")}
PREFERENCES = Path(".x-factor", "preferences.json")
VERSION = 1
MODES = {"learning": learning.MODES, "involvement": involvement.MODES}
QUESTIONS = {
    "learning": ("How would you like to learn during research?",
                 ("Off (just the result)", "Throughout (as we go)", "At the end", "Both")),
    "involvement": ("How involved would you like to be in the research?",
                    ("Let X Factor run independently", "Send me updates", "Ask me when you need me to choose")),
}


def local_directory(path, *, create=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        if create:
            path.mkdir(mode=0o700 if path.name == ".x-factor" else 0o755)
        return
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"{path} must be a local directory.")


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Preferences contain a repeated key.")
    return result


def project_preferences(project: Path | str) -> dict[str, str]:
    """Read the saved choices for new runs. An absent file yields no choices."""
    path = Path(project) / PREFERENCES
    local_directory(path.parent)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return {}
    with os.fdopen(fd, "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise ValueError(f"{path} must be a local regular file.")
        body = source.read(8193)
    try:
        if len(body) > 8192:
            raise ValueError("Preferences exceed 8 KiB.")
        saved = json.loads(body, object_pairs_hook=unique_object)
    except ValueError as error:
        raise ValueError(f"Invalid preferences in {path}. Inspect the existing file.") from error
    if (not isinstance(saved, dict) or set(saved) != {"version", *MODES}
            or type(saved["version"]) is not int or saved["version"] != VERSION
            or any(saved[name] not in values for name, values in MODES.items())):
        raise ValueError(f"Unsupported preferences in {path}. Inspect the existing file.")
    return {name: saved[name] for name in MODES}


def preference_root(workdir):
    """Find the nearest existing profile, registered skill, or Git worktree."""
    start = Path(workdir).resolve()
    for directory in (start, *start.parents):
        if directory == Path.home() or directory == directory.parent:
            if directory == start and (directory / PREFERENCES).is_file():
                return directory
            break
        settings = directory / PREFERENCES
        if (settings.exists() or settings.is_symlink() or (directory / ".git").exists()
                or (directory / SKILL).exists() or (directory / ".claude/skills/x-factor").exists()):
            return directory
    return None


def run_preferences(workdir, *, learning=None, involvement=None, interactive=False):
    """Apply run overrides and initialize project defaults on a first interactive launch."""
    explicit = {"learning": learning, "involvement": involvement}
    if all(explicit.values()):
        return explicit
    project = preference_root(workdir)
    saved = project_preferences(project) if project is not None else {}
    if interactive and not saved and not any(explicit.values()):
        project = project or Path(workdir).resolve()
        if project != Path.home() and project != project.parent:
            return setup_project(project, interactive=True, skills_dir=None)
    return {**saved, **{name: value for name, value in explicit.items() if value is not None}}


def ask(name):
    question, labels = QUESTIONS[name]
    choices = MODES[name]
    print(question, file=sys.stderr)
    for number, label in enumerate(labels, 1):
        print(f"  {number}. {label}", file=sys.stderr)
    answers = {str(index): mode for index, mode in enumerate(choices, 1)}
    answers.update((label.casefold(), mode) for label, mode in zip(labels, choices))
    if name == "learning":
        answers.update({"just the result": "off", "results only": "off",
                        "as we go": "throughout", "as work progresses": "throughout",
                        "as we go and at the end": "both", "as work progresses and at the end": "both"})
    else:
        answers.update({"ask me about consequential choices": "consult",
                        "consult me on consequential decisions": "consult"})
    while True:
        print(f"Choose 1–{len(choices)} or type a choice [{choices[0]}]: ", end="", file=sys.stderr, flush=True)
        answer = input().strip().casefold()
        value = answers.get(answer, answer or choices[0])
        if value in choices:
            return value
        print("Choose a listed number or mode.", file=sys.stderr)


def skill_directories(project, destination, *, create=False):
    directory = project
    for part in destination.parent.relative_to(project).parts:
        directory = directory / part
        local_directory(directory, create=create)


def skill_registered(project, destination, source):
    skill_directories(project, destination)
    try:
        destination.lstat()
    except FileNotFoundError:
        return False
    try:
        if destination.resolve(strict=True) == source:
            return True
    except (OSError, RuntimeError):
        pass
    raise ValueError(f"A different entry already occupies {destination}.")


def install(project, source, destination, registered, current, chosen):
    settings = project / PREFERENCES
    local_directory(settings.parent, create=True)
    temporary = None
    link = None
    try:
        if current != chosen:
            with NamedTemporaryFile(dir=settings.parent, prefix=".preferences-", mode="w",
                                    encoding="utf-8", delete=False) as out:
                temporary = Path(out.name)
                json.dump(dict(version=VERSION, **chosen), out, indent=2)
                out.write("\n")
                out.flush()
                os.fsync(out.fileno())
        if not registered:
            skill_directories(project, destination, create=True)
            target = os.path.relpath(source, destination.parent) if source.is_relative_to(project) else source
            destination.symlink_to(target, target_is_directory=True)
            link = destination
        if temporary is not None:
            if project_preferences(project) != current:
                raise ValueError("Project preferences changed during setup. Run setup again to review them.")
            if current:
                temporary.replace(settings)
            else:
                os.link(temporary, settings)
    except (OSError, ValueError, KeyboardInterrupt):
        if link is not None:
            link.unlink()
        raise
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def setup_project(project, *, learning=None, involvement=None, interactive=False, skills_dir=SKILL.parent, host=None):
    project = Path(project).resolve(strict=True)
    if host is not None:
        if host not in HOST_SKILLS or skills_dir != SKILL.parent:
            raise ValueError("Choose a supported host shortcut or a project-relative skills directory.")
        skills_dir = HOST_SKILLS[host].parent
    destination = None
    if skills_dir is not None:
        directory = Path(skills_dir)
        if not str(skills_dir) or directory.is_absolute() or ".." in directory.parts:
            raise ValueError("The skills directory must be project-relative with no '..' components.")
        destination = project / directory / SKILL.name
    explicit = {"learning": learning, "involvement": involvement}
    source = (ENGINE / SKILL).resolve()
    if destination is not None and not (source / "SKILL.md").is_file():
        raise ValueError("This checkout is missing its X Factor skill.")
    initial = project_preferences(project)
    directory = os.open(project, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        registered = destination is None or skill_registered(project, destination, source)
        current = project_preferences(project)
        chosen = {}
        for name, values in MODES.items():
            value = explicit[name]
            if value is not None:
                if value not in values:
                    raise ValueError(f"Invalid {name} choice.")
                if initial.get(name) != current.get(name) and value != current.get(name):
                    raise ValueError(f"Another setup saved a different {name} choice. Review it before updating.")
            elif name in current:
                value = current[name]
            else:
                value = ask(name) if interactive else values[0]
            chosen[name] = value
        install(project, source, destination, registered, current, chosen)
    finally:
        os.close(directory)
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Existing project directory (default: nearest project or current directory)")
    registration = parser.add_mutually_exclusive_group()
    registration.add_argument("--skills-dir", default=str(SKILL.parent), metavar="DIR",
                              help="Project-relative skill discovery directory (default: .agents/skills)")
    registration.add_argument("--host", choices=HOST_SKILLS, help=argparse.SUPPRESS)
    parser.add_argument("--learning", choices=MODES["learning"], help="Teaching schedule for new investigations")
    parser.add_argument("--involvement", choices=MODES["involvement"], help="Work independently (autonomous), send updates (updates), or ask when you need me to choose (consult)")
    args = parser.parse_args()
    project = args.project or preference_root(Path.cwd()) or Path.cwd()
    folder = HOST_SKILLS[args.host].parent if args.host else args.skills_dir
    try:
        chosen = setup_project(project, learning=args.learning, involvement=args.involvement,
                               interactive=sys.stdin.isatty() and sys.stderr.isatty(), skills_dir=folder)
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "Setup stopped. Run setup again when you are ready.\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Setup failed. {error}\n")
    print(json.dumps({"project": str(project.resolve()), "skill": str(Path(folder) / SKILL.name), **chosen}, indent=2))


if __name__ == "__main__":
    main()

"""Exercise a clean installation and upgrades with unmodified trusted checkouts."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TRANSITION = "2b3de64b8bcefe8d629858cd8f8574e2a42494fc"
UPSTREAM = "636c0d3d2488a4503b1fb4fd22ef1e138489ad9f"
FILES = ("research", "xfactor.py", "research_policy.py", ".agents", "integrations",
         "docs", "examples", "catalog", "CLI.md", "AGENTS.md")


def install(source, target):
    target.mkdir(parents=True)
    files = FILES + (("zfactor.py",) if (source / "zfactor.py").is_file() else ())
    for name in files:
        member = source / name
        if member.is_dir():
            shutil.copytree(member, target / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(member, target / name)


def invoke(cwd, exe, *args):
    result = subprocess.run([sys.executable, "-B", "-S", exe, *args], cwd=cwd, text=True,
                            input="", capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError(result.stderr)
    return json.loads(result.stdout)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, failure):
    if not condition:
        raise ValueError(failure)


def git(where, *args):
    return subprocess.run(["git", *args], cwd=where, stdin=subprocess.DEVNULL,
                          check=True, text=True, stdout=subprocess.PIPE, timeout=180).stdout.strip()


def check_release(engine):
    obsolete = [path.relative_to(engine) for path in (engine / "integrations").glob("*")
                if path.stem in {"learning", "practice", "study"} or path.stem.startswith("study_")]
    # A filesystem copy can include empty directories which Git never ships.
    obsolete += [path.relative_to(engine) for path in (engine / "examples/learning-journey").rglob("*")
                 if path.is_file() or path.is_symlink()]
    if (engine / "docs/learning.md").exists():
        obsolete.append("docs/learning.md")
    require(not obsolete, f"Obsolete engine paths in installation {obsolete}")


def exercise(source, version):
    with TemporaryDirectory() as tmp:
        project = Path(tmp).resolve() / "project with spaces"
        home = project / {"current": ".z-factor", "transition": ".project-z"}.get(version, ".x-factor")
        engine = home / "engine"
        if version in {"upstream", "transition"}:
            # A real update exercises Git's removal of old tracked modules.
            head = git(ROOT, "rev-parse", "HEAD")
            git(ROOT, "clone", "--no-checkout", "--no-hardlinks", str(ROOT), str(engine))
            base = UPSTREAM if version == "upstream" else TRANSITION
            git(engine, "checkout", "-q", "--detach", base)
            require((engine / "integrations/study.py").is_file() == (base == UPSTREAM), "Wrong update fixture")
        else:
            install(source, engine)
        cli = engine / "research"
        setup = ["--setup", "--project", project, "--involvement", "updates"]
        if version == "transition":
            setup += ["--knowledge", "isolated", "--stack-tool", "none", "--no-vault"]
        elif version != "current":
            setup += ["--learning", "throughout"]  # Only the prior checkout receives this retired flag.
        if version in {"previous", "upstream"}:
            setup += ["--study-open", "manual", "--knowledge", "isolated"]
        invoke(project, cli, *setup)
        run = project / "research-runs" / "pending"
        initial = invoke(project, cli, "--native", "--run", run, "Investigate a mass balance.")
        saved = run / "state.json"
        profile = home / "preferences.json"
        notes = run / ".learner-practice" / "response.json"
        notes.parent.mkdir(exist_ok=True)
        notes.write_bytes(b'{"draft":"user owned"}')
        checkpoint, settings, private = map(digest, (saved, profile, notes))
        if version in {"upstream", "transition"}:
            git(engine, "merge", "--quiet", "--ff-only", head)
            require(git(engine, "rev-parse", "HEAD") == head, "Incorrect upgrade revision")
        elif version != "current":
            engine.rename(project / "previous-release")
            install(ROOT, engine)
        check_release(engine)
        restored = invoke(project, cli, "--resume", saved)
        for key in ("request_id", "objective", "remaining"):
            require(initial[key] == restored[key], f"Unexpected change to pending {key}")
        require("learning" not in restored and checkpoint == digest(saved) and settings == digest(profile),
                "Read-only upgrade changed the saved run or settings")
        hosts = ["opencode", "claude-code", "codex"]
        for host in hosts:
            entry = invoke(project, cli, "--setup", "--host", host)
            require((project / entry["skill"]).resolve() == (engine / ".agents/skills/z-factor").resolve(),
                    f"{host} resolved to the wrong checkout")
            require("learning" not in entry and "study" not in json.dumps(entry).lower()
                    and entry["involvement"] == "updates", f"Incorrect settings for {host}")
        require(all(not (project / ".agents/skills" / old).is_symlink() for old in ("x-factor", "project-z")),
                "Stale skill registration")
        require(profile.is_file() and list(project.glob(".*/preferences.json")) == [profile],
                "Split preferences after upgrade")
        require(invoke(project, engine / "zfactor.py", "next", run) == restored, "New CLI changed first response")
        other = invoke(project, cli, "--native", "--run", run.with_name("next"), "Continue the mass balance.")
        require("learning" not in other and digest(notes) == private and digest(saved) == checkpoint,
                "Private files or prior research changed")
        if version in {"previous", "upstream", "transition"}:
            current = json.loads((run.with_name("next") / "state.json").read_bytes())
            require(current["config"].get("knowledge") == "isolated", "The upgrade broadened access")
        return dict(base=version, hosts=hosts, same_request=True, remaining=restored["remaining"],
                    original_packet_bytes=len(json.dumps(initial)), resumed_packet_bytes=len(json.dumps(restored)),
                    private_files_preserved=True, checkpoint_preserved=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, help="Trusted local checkout at 45fef7e")
    parser.add_argument("--older", type=Path, help="Trusted local checkout at 2d34193")
    parser.add_argument("--git-upgrade", action="store_true",
                        help="Fast-forward disposable X Factor and Project Z clones to the committed HEAD")
    args = parser.parse_args()
    if args.git_upgrade:
        for base in ("upstream", "transition"):
            print(json.dumps(exercise(ROOT, base)), flush=True)
    for name, tree in (("current", ROOT), ("previous", args.previous), ("older", args.older)):
        if tree is not None:
            print(json.dumps(exercise(tree.resolve(strict=True), name)), flush=True)


if __name__ == "__main__":
    main()

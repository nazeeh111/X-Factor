"""Select shallow research run stores from the caller's saved knowledge scope."""
import heapq
import itertools
import os
import stat
import sys
from contextlib import contextmanager
from pathlib import Path

MODES = ("isolated", "project", "authorized")
FIELDS = ("knowledge", "knowledge_projects", "knowledge_root")
MAX_PROJECTS = 16
MAX_PEERS = 64
MAX_RECORD = 4 * 1024 * 1024
MAX_BYTES = 32 * 1024 * 1024


def directory(value, base):
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError("Choose a project directory or a research run store.")
    path = base / Path(value).expanduser()
    # macOS publishes /tmp and /var as system aliases for /private paths.
    # Save their canonical form, but never rebind a grant through a user symlink.
    if sys.platform == "darwin" and len(path.parts) > 1 and path.parts[1] in {"tmp", "var"}:
        alias = Path("/", path.parts[1])
        if alias.resolve() == Path("/private") / path.parts[1]:
            path = alias.resolve() / path.relative_to(alias)
    for component in (*reversed(path.parents), path):
        if component.is_symlink():
            raise ValueError(f"Choose the actual knowledge directory: {component}")
    path = path.resolve(strict=True)
    if not path.is_dir() or Path.home().resolve().is_relative_to(path):
        raise ValueError(f"Choose a specific project or run store: {path}")
    return path


def configure(config, args, run):
    trusted = config.get("knowledge")
    configured = config.get("knowledge_projects")
    requested = args.knowledge
    if trusted is None and configured is None and not (requested or args.knowledge_project or args.knowledge_root):
        return
    if trusted is not None and trusted not in MODES:
        raise ValueError("Unknown knowledge scope.")
    if args.knowledge_project and requested in ("project", "isolated"):
        raise ValueError("--knowledge-project requires authorized knowledge.")
    if configured is not None and (not isinstance(configured, list) or len(configured) > MAX_PROJECTS):
        raise ValueError(f"Choose at most {MAX_PROJECTS} knowledge projects.")
    if args.knowledge_project and len(args.knowledge_project) > MAX_PROJECTS:
        raise ValueError(f"Choose at most {MAX_PROJECTS} knowledge projects.")
    mode = requested or trusted or ("authorized" if configured or args.knowledge_project else "project")
    if trusted is not None:
        mode = MODES[min(MODES.index(mode), MODES.index(trusted))]
    if config.get("memory", True) is False:
        mode = "isolated"
    base = args.config.resolve().parent if args.config else Path.cwd()
    owner = args.knowledge_root or config.get("knowledge_root")
    if owner is None:
        owner = run.parent.parent if run.parent.name == "research-runs" else run.parent
    owner = directory(owner, Path.cwd() if args.knowledge_root else base)
    if "knowledge_root" in config and owner != directory(config["knowledge_root"], base):
        raise ValueError("The selected project differs from the configured knowledge root.")
    config.update(knowledge=mode, knowledge_root=str(owner))
    if mode == "authorized":
        allowed = list(dict.fromkeys(directory(item, base) for item in (configured or [])))
        selected = (list(dict.fromkeys(directory(item, Path.cwd()) for item in args.knowledge_project))
                    if args.knowledge_project is not None else allowed)
        if not selected:
            raise ValueError("Authorized knowledge requires at least one selected project.")
        if configured is not None and not set(selected).issubset(allowed):
            raise ValueError("The selected knowledge projects exceed the configured allowlist.")
        config["knowledge_projects"] = list(map(str, selected))
    else:
        config.pop("knowledge_projects", None)
    if mode == "isolated":
        config["memory"] = False


def retain_grant(config, previous, *, base=None):
    """Intersect replacement restrictions with the previous grant. Saved grants use absolute paths."""
    mode = config.get("knowledge")
    if mode is not None and mode not in MODES:
        raise ValueError("Unknown knowledge scope.")
    selected = config.get("knowledge_projects")
    if selected is not None and (not isinstance(selected, list) or len(selected) > MAX_PROJECTS
                                 or not all(isinstance(value, str) and value for value in selected)):
        raise ValueError(f"Choose at most {MAX_PROJECTS} knowledge directories.")
    for key in FIELDS:
        if key in previous:
            config[key] = previous[key]
        else:
            config.pop(key, None)
    if mode == "isolated" or previous.get("memory", True) is False or config.get("memory", True) is False:
        config["memory"] = False
        config["knowledge"] = "isolated"
    elif mode == "project" and config.get("knowledge") != "isolated":
        config["knowledge"] = "project"
    if config.get("knowledge") == "authorized" and selected is not None:
        limit = {str(directory(value, base)) for value in selected} if base is not None else set(selected)
        config["knowledge_projects"] = [value for value in previous["knowledge_projects"] if value in limit]
        if not config["knowledge_projects"]:
            config["knowledge"] = "project"
    if config.get("knowledge") != "authorized":
        config.pop("knowledge_projects", None)


def stores(run, config):
    """Yield (directory, external) pairs. No lookup follows a peer's own allowlist."""
    owner = config.get("knowledge_root")
    if owner is None:
        if not Path.home().resolve().is_relative_to(run.parent):
            yield run.parent, False
        return
    owner = Path(owner)
    seen = set()
    local = [owner / "research-runs"]
    if run.parent.is_relative_to(owner):
        local.append(run.parent)
    for store in local:
        if store not in seen:
            seen.add(store)
            yield store, False
    if config.get("knowledge") == "authorized":
        for name in config["knowledge_projects"]:
            project = Path(name)
            # A selected project exposes its conventional store; a custom store can
            # be named directly. Both layouts have exactly one level of run entries.
            for store in (project / "research-runs", project):
                if store not in seen:
                    seen.add(store)
                    yield store, True


@contextmanager
def open_directory(path):
    """Open the pinned absolute path component by component without following symlinks."""
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("Expected a canonical knowledge directory.")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(path.anchor, flags)
    try:
        for name in path.parts[1:]:
            child = os.open(name, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


@contextmanager
def state_stream(directory_fd, name):
    run = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory_fd)
    try:
        fd = os.open("state.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=run)
    finally:
        os.close(run)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Expected a regular peer snapshot.")
        yield source, info.st_size


def external_records(store, budget):
    """Bound directory enumeration, selected snapshots and total bytes across stores."""
    with open_directory(store) as directory_fd:
        candidates = []
        with os.scandir(directory_fd) as entries:
            for entry in itertools.islice(entries, 4096):
                if entry.name.startswith(".") or not entry.is_dir(follow_symlinks=False):
                    continue
                candidates.append((entry.stat(follow_symlinks=False).st_mtime_ns, entry.name))
        for _, name in heapq.nlargest(MAX_PEERS, candidates):
            try:
                with state_stream(directory_fd, name) as (source, size):
                    limit = min(MAX_RECORD, budget[0])
                    if not 0 < size <= limit:
                        continue
                    data = source.read(size + 1)
                    budget[0] -= len(data)
                    if len(data) == size:
                        yield store / name / "state.json", data
            except (OSError, ValueError):
                continue

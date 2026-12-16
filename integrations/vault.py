"""Optional project destination for explicit Markdown handoffs."""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
from tempfile import NamedTemporaryFile

RECORD = Path(".project-z/vault.json")


def read_choice(project):
    from integrations.setup import local_directory, settings_path, unique_object

    path = settings_path(project, RECORD)
    local_directory(path.parent)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as source:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f"Invalid vault record at {path}.")
        raw = source.read(8193)
    if len(raw) <= 8192:
        item = json.loads(raw, object_pairs_hook=unique_object)
        if isinstance(item, dict) and type(item.get("version")) is int and item["version"] == 1:
            if item == {"version": 1, "vault": None}:
                return item
            if (item.keys() == {"version", "vault", "device", "inode"}
                    and isinstance(item["vault"], str) and Path(item["vault"]).is_absolute()
                    and all(type(item[key]) is int for key in ("device", "inode"))):
                return item
    raise ValueError(f"Unrecognized vault record at {path}.")


def ask():
    print("Save research handoffs to an Obsidian vault when you ask?\n"
          "  1. Skip\n  2. Use an existing folder\n  3. Create a new vault folder", file=sys.stderr)
    while True:
        try:
            print("Choose [1]: ", end="", file=sys.stderr, flush=True)
            choice = input().strip().casefold()
            if choice in ("", "1", "skip", "no"):
                return "skip", None
            if choice in ("2", "existing", "3", "create"):
                print("Vault folder (blank to cancel): ", end="", file=sys.stderr, flush=True)
                path = input().strip()
                if path:
                    return ("create" if choice in ("3", "create") else "existing"), path
                return None, None
        except EOFError:
            return None, None
        print("Choose 1, 2 or 3.", file=sys.stderr)


def write_choice(record, chosen):
    with NamedTemporaryFile(dir=record.parent, mode="w", encoding="utf-8", delete=False) as out:
        temp = Path(out.name)
        try:
            json.dump(chosen, out)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
            temp.replace(record)
        finally:
            temp.unlink(missing_ok=True)


@contextmanager
def project_lock(project, operation):
    directory = os.open(project, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(directory, operation)
        yield
    finally:
        os.close(directory)


def configure(project, mode, folder, interactive):
    initial = read_choice(project)
    created = None
    with project_lock(project, fcntl.LOCK_EX):
        saved = read_choice(project)
        if mode is not None and saved != initial:
            raise ValueError("The vault choice changed during setup. Review it before reconnecting.")
        if mode is None and saved is None and interactive:
            mode, folder = ask()
        try:
            if mode is not None:
                chosen = {"version": 1, "vault": None}
                if mode != "skip":
                    if not folder or not str(folder).strip():
                        raise ValueError("Enter the vault folder path.")
                    path = project / Path(folder).expanduser()
                    if mode == "create" and not (saved and saved["vault"] == str(path.resolve())):
                        path.mkdir(mode=0o700)
                        created = path
                    path = path.resolve(strict=True)
                    info = path.stat()
                    if not stat.S_ISDIR(info.st_mode):
                        raise ValueError(f"Choose a directory for your vault: {path}")
                    chosen.update(vault=str(path), device=info.st_dev, inode=info.st_ino)
                    if mode == "create" and saved and saved["vault"] == str(path) and chosen != saved:
                        raise ValueError("The vault folder was replaced. Select it with --vault DIR to reconnect.")
                if chosen != saved:
                    from integrations.setup import settings_path
                    write_choice(settings_path(project, RECORD), chosen)
                saved = chosen
            return {"vault_offer_answered": saved is not None, "vault": saved["vault"] if saved else None}
        except BaseException:
            if created is not None:
                try:
                    created.rmdir()
                except OSError:
                    pass  # Another program may already have placed notes in the new folder.
            raise


def save(project, objective, text):
    with project_lock(project, fcntl.LOCK_SH):
        return save_snapshot(read_choice(project), objective, text)


def save_snapshot(saved, objective, text):
    if not saved or not saved["vault"]:
        raise ValueError("Choose a vault first with research --setup --vault DIR or --create-vault DIR.")
    vault = Path(saved["vault"])
    try:
        fd = os.open(vault, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as exc:
        raise ValueError("The vault is unavailable. Reconnect it with research --setup --vault DIR.") from exc
    try:
        info = os.fstat(fd)
        if (info.st_dev, info.st_ino) != (saved["device"], saved["inode"]):
            raise ValueError("The vault folder changed. Reconnect it with research --setup --vault DIR.")
        data = (text + "\n").encode("utf-8")
        title = " ".join(re.findall(r"[^\W_]+", objective)[:10])[:65].strip() or "Research"
        # Keep the complete filename below ordinary filesystems' UTF-8 component limit.
        title = title.encode("utf-8")[:180].decode("utf-8", errors="ignore").rstrip()
        name = f"{title} - {hashlib.sha256(data).hexdigest()[:12]}.md"
        # Publish the complete note in one operation. The directory descriptor pins the destination.
        temporary = ".xf-note-" + secrets.token_hex(16)
        write_fd = os.open(temporary, os.O_EXCL | os.O_WRONLY | os.O_CREAT, 0o600, dir_fd=fd)
        try:
            with os.fdopen(write_fd, "wb") as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
            try:
                os.link(temporary, name, src_dir_fd=fd, dst_dir_fd=fd)
            except FileExistsError:
                existing = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
                with os.fdopen(existing, "rb") as source:
                    if not stat.S_ISREG(os.fstat(existing).st_mode) or source.read(len(data) + 1) != data:
                        raise ValueError(f"An edited or different note occupies {vault / name}. Rename it to save another copy.")
        finally:
            os.unlink(temporary, dir_fd=fd)
        return vault / name
    finally:
        os.close(fd)

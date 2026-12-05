"""Manage the optional per-run Study window on POSIX desktops."""

from contextlib import contextmanager
import fcntl
import hashlib
import os
from pathlib import Path
import selectors
import socket
import stat
import subprocess
import sys
import threading
import time

IDLE_SECONDS = 30 * 60


def control_path(run):
    # A fixed short path also fits the macOS Unix-socket path limit.
    folder = Path("/tmp") / f"x-factor-study-{os.geteuid()}"
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError("Study needs an owner-private local socket directory.")
    key = hashlib.sha256(os.fsencode(run.resolve())).hexdigest()[:40]
    return folder / key


@contextmanager
def locked_directory(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def command(path, action):
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(3)
        client.connect(os.fspath(path))
        client.sendall(action.encode("ascii"))
        client.shutdown(socket.SHUT_WR)
        with client.makefile("rb") as reply:
            line = reply.readline(256)
    if not line.endswith(b"\n"):
        raise OSError("Study did not finish starting.")
    return line.decode("ascii").strip()


def window(run, action, target=""):
    run = Path(run).resolve()
    if action != "stop" and not (run / "state.json").is_file():
        raise ValueError("Choose a research run containing state.json.")
    message = action + (" " + target if target else "")
    path = control_path(run)
    with locked_directory(path.parent):
        try:
            return command(path, message)
        except (FileNotFoundError, ConnectionRefusedError):
            path.unlink(missing_ok=True)
        if action == "stop":
            return "Study is closed."
        # Bind before spawning so concurrent callers always reach the same worker.
        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(os.fspath(path))
            listener.listen(4)
            child = None
            try:
                child = subprocess.Popen(
                    [sys.executable, "-I", "-B", __file__, str(run), str(listener.fileno())],
                    pass_fds=(listener.fileno(),), start_new_session=True, stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                return command(path, message)
            except BaseException:
                if child is not None:
                    child.kill()
                    child.wait()
                path.unlink(missing_ok=True)
                raise


def serve_window(run, control):
    import webbrowser
    from integrations import study

    path = control_path(run)
    inode = path.lstat().st_ino
    try:
        with study.serve(run) as server, selectors.DefaultSelector() as events:
            deadline = time.monotonic() + IDLE_SECONDS

            class ActiveHandler(study.Handler):
                def respond(self, post):
                    nonlocal deadline
                    if (self.headers.get("Host") == f"127.0.0.1:{server.server_port}"
                            and self.path.startswith(server.prefix)):
                        deadline = time.monotonic() + IDLE_SECONDS
                    super().respond(post)

            server.RequestHandlerClass = ActiveHandler
            url = f"http://127.0.0.1:{server.server_port}{server.prefix}"
            events.register(server, selectors.EVENT_READ)
            events.register(control, selectors.EVENT_READ)
            while (run / "state.json").is_file() and time.monotonic() < deadline:
                for event, _ in events.select(min(60, max(0, deadline - time.monotonic()))):
                    if event.fileobj is server:
                        server.handle_request()
                        continue
                    with control.accept()[0] as client:
                        client.settimeout(1)
                        try:
                            with client.makefile("rb") as request:
                                action, _, target = request.read(512).partition(b" ")
                            if action == b"stop":
                                # Close new connections before acknowledging the stop.
                                control.close()
                                client.sendall(b"Study is closed.\n")
                                return
                            if action not in (b"open", b"auto"):
                                continue
                            destination = url + target.decode("ascii")
                            threading.Thread(target=webbrowser.open_new_tab, args=(destination,), daemon=True).start()
                            deadline = time.monotonic() + IDLE_SECONDS
                            client.sendall(destination.encode("ascii") + b"\n")
                        except OSError:
                            continue
    finally:
        control.close()
        # Another launcher may already have replaced a stale endpoint.
        with locked_directory(path.parent):
            try:
                if path.lstat().st_ino == inode:
                    path.unlink()
            except FileNotFoundError:
                pass


def announce(run, action, target=""):
    import shlex
    try:
        answer = window(run, action, target)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Study could not open ({exc}). Retry with ./research --study {shlex.quote(str(run))} --open.",
              file=sys.stderr)
        return False
    if action == "stop":
        print(answer, file=sys.stderr)
    else:
        print(f"Study: {answer}", file=sys.stderr)
        print("Open the address above if your browser did not appear.", file=sys.stderr)
        print(f"Manage this local Study session with ./research --study {shlex.quote(str(run))} --open or --stop.",
              file=sys.stderr)
    return True


def schedule(run, state):
    """Open one current verified finding at the learner's chosen milestone."""
    from integrations import setup
    from integrations.practice import PRIVATE_DIRECTORY

    # Only the calling project or an enclosing project can supply browser consent.
    # The recorded owner alone is insufficient when opening a copied run.
    owner = state["config"].get("knowledge_root")
    if not owner or Path(owner) not in (setup.preference_root(Path.cwd()), setup.preference_root(run)):
        return
    if setup.project_preferences(owner).get("study_open") != "auto":
        return
    run_id = state.get("id")
    if not isinstance(run_id, str) or not run_id.isalnum() or len(run_id) > 64:
        return
    marker = "auto-offered-" + run_id
    if (run / PRIVATE_DIRECTORY / "study" / marker).is_file():
        return
    from integrations import study, study_lessons, study_views
    cards = study_lessons.catalog(run)[1]
    card = next((c for c in cards.values() if c["finding"]["status"] == "verified"), None)
    if card is None:
        return
    with study.history_directory(run, create=True) as directory:
        try:
            fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
        except FileExistsError:
            return
        os.close(fd)
    # A headless or restricted session gets one actionable fallback. Manual open retries.
    announce(run, "auto", study_views.finding_path(card))


if __name__ == "__main__":
    # Isolated Python ignores user site packages and the caller's import paths.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    serve_window(Path(sys.argv[1]), socket.socket(fileno=int(sys.argv[2])))

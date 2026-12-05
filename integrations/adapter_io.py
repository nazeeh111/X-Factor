"""Exchange a prompt and bounded stdout with a configured POSIX command."""

from contextlib import contextmanager
import os
import select
import selectors
import signal
import subprocess
import sys
import threading
import time


def has_exited(child):
    return os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None


def stop_group(child):
    try:
        os.killpg(child.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError:
        # Darwin can report EPERM when only the unreaped leader remains.
        if sys.platform != "darwin" or not has_exited(child):
            raise


def reap(child):
    try:
        child.wait(timeout=1)
    except subprocess.TimeoutExpired:
        # A kernel operation may delay exit after SIGKILL.
        pass


def guard_command(owner, argv):
    """Own the nested group until its leader exits or the controlling pipe closes."""
    with os.fdopen(owner, "rb", buffering=0) as lifetime:
        child = subprocess.Popen(argv, start_new_session=True)
        try:
            while not has_exited(child):
                # Only the immediate caller holds a writer. Its death closes it
                # even when an outer deadline stops the caller without unwinding.
                if select.select([lifetime], [], [], .02)[0]:
                    break
        finally:
            stop_group(child)
            reap(child)
    if child.returncode is None:
        return 1
    if child.returncode < 0:
        os.kill(os.getpid(), -child.returncode)
        return 128 - child.returncode
    return child.returncode


@contextmanager
def managed_command(argv, *, cwd, env, stderr):
    environment = dict(os.environ if env is None else env)
    nested = environment.get("X_FACTOR_MANAGED_COMMAND") == "1"
    environment["X_FACTOR_MANAGED_COMMAND"] = "1"
    owner = writer = None
    child = None
    # Defer the CLI's normal Ctrl-C only across Popen's handle acquisition.
    # The child keeps its normal signal mask and exec signal dispositions.
    defer = (threading.current_thread() is threading.main_thread()
             and signal.getsignal(signal.SIGINT) is signal.default_int_handler)
    interrupted = False

    def remember(signum, frame):
        nonlocal interrupted
        interrupted = True

    try:
        if nested:
            owner, writer = os.pipe()
            argv = [sys.executable, "-I", "-S", os.path.abspath(__file__), str(owner), *argv]
        if defer:
            signal.signal(signal.SIGINT, remember)
        try:
            child = subprocess.Popen(argv, cwd=cwd, env=environment, stdin=subprocess.PIPE, stderr=stderr,
                                     stdout=subprocess.PIPE, start_new_session=True,
                                     pass_fds=(owner,) if nested else ())
        finally:
            if defer:
                signal.signal(signal.SIGINT, signal.default_int_handler)
        if interrupted:
            raise KeyboardInterrupt
        yield child, nested
    finally:
        if owner is not None:
            os.close(owner)
        if writer is not None:
            os.close(writer)
        if child is not None:
            try:
                if not nested:
                    stop_group(child)
            finally:
                child.stdin.close()
                child.stdout.close()
                reap(child)


def exchange(argv, payload, *, cwd, env, timeout, limit, stderr=None):
    deadline = time.monotonic() + timeout
    head = bytearray()
    received = sent = 0
    drain_deadline = None
    with managed_command(argv, cwd=cwd, env=env, stderr=stderr) as (child, nested):
        with selectors.DefaultSelector() as streams:
            streams.register(child.stdout, selectors.EVENT_READ)
            streams.register(child.stdin, selectors.EVENT_WRITE)
            while True:
                now = time.monotonic()
                if drain_deadline is None:
                    if now >= deadline:
                        raise subprocess.TimeoutExpired(argv, timeout)
                    if has_exited(child):
                        # Flush buffered output without waiting indefinitely for
                        # EOF from a worker that inherited a pipe.
                        if not nested:
                            stop_group(child)
                        drain_deadline = min(deadline, now + .2)
                        if not child.stdin.closed:
                            streams.unregister(child.stdin)
                            child.stdin.close()
                if drain_deadline is not None and (not streams.get_map() or now >= drain_deadline):
                    break
                left = (drain_deadline if drain_deadline is not None else deadline) - now
                if not streams.get_map():
                    time.sleep(min(left, .01))
                    continue
                ready = streams.select(min(left, .05))
                if not ready and drain_deadline is not None:
                    break
                for key, _ in ready:
                    if key.fileobj is child.stdout:
                        chunk = os.read(key.fd, 65536)
                        if not chunk:
                            streams.unregister(child.stdout)
                        else:
                            received += len(chunk)
                            head.extend(chunk if limit is None else chunk[:max(0, limit - len(head))])
                    else:
                        try:
                            sent += os.write(key.fd, payload[sent:sent + select.PIPE_BUF])
                        except BrokenPipeError:
                            sent = len(payload)
                        if sent == len(payload):
                            streams.unregister(child.stdin)
                            child.stdin.close()
    return subprocess.CompletedProcess(argv, child.returncode), bytes(head), received


if __name__ == "__main__":
    sys.exit(guard_command(int(sys.argv[1]), sys.argv[2:]))

"""Exchange a prompt and bounded stdout with a configured POSIX command."""

import os
import select
import selectors
import subprocess
import time


def exchange(argv, payload, *, cwd, env, timeout, limit):
    # Drain stdout while writing stdin. Either stream can exceed the pipe buffer.
    with subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
        deadline = time.monotonic() + timeout
        head = bytearray()
        received = sent = 0
        try:
            with selectors.DefaultSelector() as streams:
                streams.register(child.stdout, selectors.EVENT_READ)
                streams.register(child.stdin, selectors.EVENT_WRITE)
                while streams.get_map():
                    left = deadline - time.monotonic()
                    if left <= 0:
                        raise subprocess.TimeoutExpired(argv, timeout)
                    ready = streams.select(min(left, .2))
                    if not ready and child.poll() is not None:
                        # A detached descendant can inherit an unused descriptor.
                        break
                    for key, _ in ready:
                        if key.fileobj is child.stdout:
                            chunk = os.read(key.fd, 65536)
                            if not chunk:
                                streams.unregister(child.stdout)
                            else:
                                received += len(chunk)
                                head.extend(chunk[:max(0, limit - len(head))])
                        else:
                            try:
                                sent += os.write(key.fd, payload[sent:sent + select.PIPE_BUF])
                            except BrokenPipeError:
                                sent = len(payload)
                            if sent == len(payload):
                                streams.unregister(child.stdin)
                                child.stdin.close()
                status = child.wait(timeout=max(0, deadline - time.monotonic()))
        except BaseException:
            child.kill()
            raise
    return subprocess.CompletedProcess(argv, status), bytes(head), received

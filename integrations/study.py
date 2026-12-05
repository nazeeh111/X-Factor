"""Launch the optional local learning application with python3 -m integrations.study RUN."""

import argparse
import contextlib
import copy
import fcntl
import json
import os
import secrets
import stat
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from integrations import practice
from integrations import study_lessons as lessons
from integrations import study_views as views


@contextlib.contextmanager
def history_directory(run, create):
    """Open only owner-private directories beneath the run; serialize competing app instances."""
    descriptors = []
    try:
        parent = os.open(run, os.O_RDONLY | os.O_DIRECTORY)
        descriptors.append(parent)
        for name in (practice.PRIVATE_DIRECTORY, "study"):
            if create:
                try:
                    os.mkdir(name, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
            try:
                parent = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            except FileNotFoundError:
                yield None
                return
            descriptors.append(parent)
            info = os.fstat(parent)
            if info.st_uid != os.geteuid() or info.st_mode & 0o077:
                raise ValueError(
                    "The study history needs a directory owned only by your account (mode 0700)."
                )
        fcntl.flock(parent, fcntl.LOCK_EX)
        yield parent
    finally:
        for fd in reversed(descriptors):
            os.close(fd)


def saved_events(directory):
    if directory is None:
        return None
    try:
        fd = os.open(practice.SESSION, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    except FileNotFoundError:
        return None
    with os.fdopen(fd) as source:
        info = os.fstat(source.fileno())
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or info.st_mode & 0o077
            or info.st_uid != os.geteuid()
        ):
            raise ValueError("The saved study history needs to be an owner-only regular file.")
        history = json.load(source)
    if history.get("format") != 1 or not isinstance(history.get("responses"), list):
        raise ValueError("This study history format is unsupported.")
    return history["responses"]


class Desk:
    def __init__(self, run, clock=time.time):
        self.run = Path(run).resolve()
        self.clock = clock
        self.memory = []
        self.lock = threading.Lock()
        self.was_saved = None

    def request(self, path, form=None):
        now = int(self.clock())
        consent = path == "save" and form is not None and form.get("consent") == "yes"
        with self.lock, history_directory(self.run, create=consent) as directory:
            # Recovery and deletion also work when a research source is unavailable.
            if path == "erase" and form is not None:
                if form.get("confirm") != "erase":
                    raise ValueError("Confirm deletion in the privacy screen.")
                if directory is not None and self.was_saved is not False:
                    for name in (practice.SESSION, practice.STAGING):
                        practice.remove_file(directory, name)
                    os.fsync(directory)
                self.memory, self.was_saved = [], False
                return "redirect", "privacy"
            shared = saved_events(directory)
            if self.was_saved is None:
                self.was_saved = shared is not None
            if self.was_saved and shared is None:
                self.memory, self.was_saved = [], False
            saved = self.was_saved
            events = shared if saved else copy.deepcopy(self.memory)
            if path == "export" and form is not None:
                return "export", json.dumps({"format": 1, "responses": events}, ensure_ascii=False, indent=2)
            if path == "privacy" and form is None:
                return "page", views.privacy(saved, events)
            if path == "save" and form is not None:
                if form.get("consent") != "yes":
                    raise ValueError("Choose Save history on this device in Privacy.")
                if shared is not None and not saved and self.memory:
                    raise ValueError(
                        "Another launch saved its own history. Download this session in Privacy to keep a copy. Reopen the app to resume the saved history."
                    )
                if shared is None:
                    self.persist(directory, events)
                self.memory, self.was_saved = [], True
                return "redirect", "privacy"
            path, _, query = path.partition("?")
            objective, cards, blocked = lessons.catalog(self.run)
            if not path and form is None:
                return "page", views.home(objective, cards, blocked, events, now, saved)
            if path == "history" and form is None:
                return "page", views.history(cards, events)
            action, slash, key = path.partition("/")
            if not slash or action not in {"study", "source", "answer", "reflect"}:
                raise LookupError("Page not found.")
            if key not in cards:
                raise ValueError(
                    "This finding has no current checked evidence. Return to the study desk to see the latest assessment."
                )
            card = cards[key]
            stage, last, due = lessons.status(card, events, now)
            turn = sum(e["lesson"] == key for e in events)
            if form is None:
                if action == "study":
                    return "page", views.study(card, stage, last, due, turn)
                if action == "source":
                    fields = parse_qs(query, keep_blank_values=True, max_num_fields=2)
                    if fields and (set(fields) != {"field", "version"} or fields["version"] != [card["version"]]):
                        raise ValueError("This certificate link belongs to a different evidence version.")
                    return "page", views.source(card, fields.get("field", [None])[0])
                raise LookupError("Page not found.")
            if (
                card["version"] != form.get("version")
                or str(turn) != form.get("turn")
                or stage != form.get("stage")
            ):
                raise ValueError(
                    "This exercise has changed. Reopen the finding to use the current question and evidence."
                )
            if action == "answer" and stage in {"teachback", "repair", "recall", "transfer", "followup"}:
                lessons.record_response(card, events, stage, form, now, last)
            elif action == "reflect" and form.get("rating") == "retry_transfer" and (
                stage == "followup" or (stage == "compare" and last["stage"] == "followup")
            ):
                last.update(reflection="retry_transfer", reviewed_at=now)
            elif action == "reflect" and stage == "compare" and form.get("rating") in {"revisit", "ready", "followup"}:
                rating = form["rating"]
                if rating == "followup" and (last["stage"] != "transfer" or not lessons.followup(card, last)):
                    raise ValueError("There is no follow-up for this response.")
                if last.get("numeric_match") is False and rating == "ready":
                    raise ValueError("Try the calculation again before completing this exercise.")
                last.update(reflection=rating, reviewed_at=now)
            else:
                raise ValueError("This action is unavailable for the current exercise.")
            # Reject an outdated answer if registered evidence changed during the operation.
            refreshed = lessons.catalog(self.run)[1].get(key)
            if not refreshed or refreshed["version"] != card["version"]:
                raise ValueError(
                    "The evidence changed while you were responding. Reopen the current finding."
                )
            if saved:
                self.persist(directory, events)
            else:
                self.memory = events
            return "redirect", "study/" + key

    @staticmethod
    def persist(directory, events):
        practice.remove_file(directory, practice.STAGING)
        practice.save_session(directory, {"format": 1, "responses": events})


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Private URLs and responses stay out of access logs.

    def do_GET(self):
        self.respond(False)

    def do_POST(self):
        self.respond(True)

    def respond(self, post):
        address = f"127.0.0.1:{self.server.server_port}"
        prefix = self.server.prefix
        if self.headers.get("Host") != address or not self.path.startswith(prefix):
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        path = self.path[len(prefix) :]
        code, form, extra = 200, None, {}
        mime = "text/html; charset=utf-8"
        try:
            if post:
                if self.headers.get("Origin") != "http://" + address:
                    self.send_error(HTTPStatus.FORBIDDEN)
                    return
                length = int(self.headers.get("Content-Length", "0"))
                if (
                    self.headers.get_content_type() != "application/x-www-form-urlencoded"
                    or not 0 < length <= 64000
                ):
                    raise ValueError("Submit the exercise through its form.")
                fields = parse_qs(self.rfile.read(length).decode(), keep_blank_values=True, max_num_fields=12)
                if any(len(v) != 1 for v in fields.values()):
                    raise ValueError("Unexpected repeated form field.")
                form = {k: v[0] for k, v in fields.items()}
            if not post and path in {"study.css", "mark.svg"}:
                root = Path(__file__).resolve().parent
                resource = root / "study.css" if path == "study.css" else root.parent / "docs/media/mark.svg"
                mime = "text/css" if path == "study.css" else "image/svg+xml"
                body = resource.read_bytes()
            else:
                kind, value = self.server.desk.request(path, form)
                if kind == "redirect":
                    code, body = 303, b""
                    extra["Location"] = prefix + value
                elif kind == "export":
                    mime, body = "application/json", value.encode()
                    extra["Content-Disposition"] = 'attachment; filename="x-factor-study-history.json"'
                else:
                    body = views.page(prefix, *value, path=path).encode()
        except (ValueError, OSError, LookupError) as exc:
            code = 404 if isinstance(exc, LookupError) else 409
            body = views.page(prefix, *views.problem(str(exc)), path=path).encode()
        self.send_response(code)
        for name, value in extra.items():
            self.send_header(name, value)
        self.send_header("Cache-Control", "no-store")
        # Same-origin form navigations retain their Origin; off-origin requests omit the private URL.
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; base-uri 'self'; style-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'",
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(run, port=0, clock=time.time):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.prefix = "/" + secrets.token_urlsafe(24) + "/"
    server.desk = Desk(run, clock)
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Research run with committed state.json")
    parser.add_argument("--port", type=int, default=0, help="Local port (default: choose an available port)")
    args = parser.parse_args(argv)
    if not (args.run / "state.json").is_file():
        parser.error("Choose an investigation directory containing state.json.")
    try:
        listener = serve(args.run, args.port)
    except OSError as exc:
        parser.exit(
            1,
            f"Could not open the local study server: {exc}. "
            "For a read-only lesson, use python3 integrations/notebook.py RUN --output notebook.html.\n",
        )
    with listener as server:
        print(f"Open http://127.0.0.1:{server.server_port}{server.prefix}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

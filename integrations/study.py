"""Launch the optional local learning application with python3 -m integrations.study RUN."""

import argparse
import contextlib
import copy
import fcntl
import hashlib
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

import xfactor
from integrations import practice
from integrations import study_host_tutor as host_tutor
from integrations import study_lessons as lessons
from integrations import study_practice as recovery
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


def saved_session(directory):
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
    for name in ("plans", "drafts"):
        if not isinstance(history.get(name, {}), dict):
            raise ValueError("This study history format is unsupported.")
    return history


def file_revision(binding):
    """Watch links and their in-root targets, including a link that currently blocks a lesson."""
    root, relative = binding
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directories, changes = [], []
    remaining = list(reversed(relative.parts))
    try:
        directories.append(os.open(root, flags))
        while remaining:
            part = remaining.pop()
            if part == "..":
                if len(directories) == 1:
                    break
                os.close(directories.pop())
                continue
            parent = directories[-1]
            info = os.stat(part, dir_fd=parent, follow_symlinks=False)
            signature = (info.st_dev, info.st_ino, info.st_mtime_ns, info.st_ctime_ns, info.st_size)
            if stat.S_ISLNK(info.st_mode):
                changes.append(signature)
                if len(changes) >= 40:
                    break
                target = Path(os.readlink(part, dir_fd=parent))
                if target.is_absolute():
                    if not target.is_relative_to(root):
                        break
                    target = target.relative_to(root)
                    while len(directories) > 1:
                        os.close(directories.pop())
                remaining.extend(reversed(target.parts))
            elif remaining:
                directories.append(os.open(part, flags, dir_fd=parent))
            else:
                changes.append(signature)
    except OSError:
        pass  # A missing input remains watchable if the researcher restores it.
    finally:
        for fd in reversed(directories):
            os.close(fd)
    return tuple(changes)


def live_version(files):
    # Expose an opaque change token, never the local paths or contents.
    return hashlib.sha256(repr(sorted(files.items())).encode()).hexdigest()


class Desk:
    def __init__(self, run, clock=time.time, tutor_command=None):
        self.run = Path(run).resolve()
        self.clock = clock
        self.memory = self.new_session()
        self.local_drafts = {}
        self.history_id = None
        self.lock = threading.Lock()
        self.was_saved = None
        self.tutor_command = tutor_command
        self.tutor_slot = threading.Lock()
        self.tutor_previews = {}
        self.watched = ((self.run, Path("state.json")), (self.run, Path("claim-checks")))

    def request(self, path, form=None, *, observed=None):
        if path == "checkpoint" and form is None:
            files = {p: file_revision(p) for p in self.watched}
            return "checkpoint", live_version(files)
        result = self._request(path, form, observed=observed)
        if result[0] != "tutor":
            return result
        data, payload = result[1]
        if self.tutor_slot.acquire(blocking=False):
            try:
                answer = host_tutor.reply(self.tutor_command, payload, data)
            finally:
                self.tutor_slot.release()
        else:
            answer = None
        return self._request(path, form, tutor_result=(answer,), observed=observed)

    def _request(self, path, form, tutor_result=None, observed=None):
        now = int(self.clock())
        consent = path == "save" and form is not None and form.get("consent") == "yes"
        with self.lock, history_directory(self.run, create=consent) as directory:
            # Privacy operations also work when a research source is unavailable.
            if path == "erase" and form is not None:
                if form.get("confirm") != "erase":
                    raise ValueError("Confirm deletion in the privacy screen.")
                if directory is not None and self.was_saved is not False:
                    for name in (practice.SESSION, practice.STAGING):
                        practice.remove_file(directory, name)
                    os.fsync(directory)
                self.memory, self.was_saved = self.new_session(), False
                self.local_drafts = {}
                self.tutor_previews.clear()
                return "redirect", "privacy"
            shared = saved_session(directory)
            if self.was_saved is None:
                self.was_saved = shared is not None
                self.history_id = shared.get("id") if shared else None
            if self.was_saved and (shared is None or shared.get("id") != self.history_id):
                self.memory, self.was_saved = self.new_session(), False
                self.local_drafts = {}
                self.tutor_previews.clear()
            saved = self.was_saved
            session = shared if saved else copy.deepcopy(self.memory)
            events = session["responses"]
            plans = session.setdefault("plans", {})
            persist_drafts = session.get("persist_drafts", False)
            drafts = session.setdefault("drafts", {}) if saved and persist_drafts else copy.deepcopy(self.local_drafts)
            if path == "export" and form is not None:
                return "export", json.dumps(
                    {"format": 1, "responses": events, "practice_plans": plans}, ensure_ascii=False, indent=2
                )
            if path == "privacy" and form is None:
                return "page", views.privacy(saved, events, plans, drafts, persist_drafts)
            if path == "discard-drafts" and form is not None:
                if form.get("confirm") != "discard":
                    raise ValueError("Confirm draft deletion in the privacy screen.")
                # Keep empty revisions to reject delayed autosaves from older tabs.
                for draft in drafts.values():
                    draft.update(answer="", number="", revision=recovery.token())
                self.tutor_previews.clear()
                self.store(directory, session, saved, drafts)
                return "redirect", "privacy"
            if path == "draft-setting" and form is not None:
                if not saved or form.get("enabled") not in {"yes", "no"}:
                    raise ValueError("Save study history before choosing disk recovery for drafts.")
                enabled = form["enabled"] == "yes"
                session.update(persist_drafts=enabled, drafts=drafts if enabled else {})
                self.persist(directory, session)
                self.local_drafts = {} if enabled else drafts
                return "redirect", "privacy"
            if path == "save" and form is not None:
                if form.get("consent") != "yes":
                    raise ValueError("Choose Save history on this device in Privacy.")
                if shared is not None and not saved and (events or plans or recovery.has_drafts(drafts)):
                    raise ValueError(
                        "Another launch saved its own history. Download this session in Privacy to keep a copy, "
                        "or copy unfinished reasoning from the exercise. Reopen the app to resume the saved history."
                    )
                if shared is None:
                    persist_drafts = form.get("persist_drafts") == "yes"
                    session.update(persist_drafts=persist_drafts, drafts=drafts if persist_drafts else {})
                    self.persist(directory, session)
                    shared = session
                    if persist_drafts:
                        self.local_drafts = {}
                self.history_id = shared.get("id")
                self.memory, self.was_saved = self.new_session(), True
                return "redirect", "privacy"
            path, _, query = path.partition("?")
            action, slash, key = path.partition("/")
            if action == "cancel" and form is not None:
                # Cancellation remains available after a finding is revised or withdrawn.
                recovery.update_plan(action, form, {"key": key}, plans, None, now)
                if drafts.get(key, {}).get("stage") == "repeat":
                    drafts.pop(key)
                self.store(directory, session, saved, drafts)
                return "redirect", "privacy"
            def watch(root, relative):
                binding = (root, relative)
                if binding not in observed:
                    observed[binding] = file_revision(binding)

            objective, cards, blocked = lessons.catalog(self.run, watch if observed is not None else None)
            if observed is not None:
                self.watched = tuple(observed)
            if not path and form is None:
                return "page", views.home(objective, cards, blocked, events, now, saved, plans, drafts)
            if path == "history" and form is None:
                return "page", views.history(cards, events)
            if not slash or action not in {"study", "source", "answer", "reflect", "revise", "draft", "schedule", "tutor", "question"}:
                raise LookupError("Page not found.")
            if key not in cards:
                raise ValueError(
                    "This finding has no current checked evidence. Return to the study desk to see the latest assessment."
                )
            card = cards[key]
            plan = recovery.current_plan(card, plans)
            stage, last, due = lessons.status(card, events, now, plan)
            turn = sum(e["lesson"] == key for e in events)
            scope = recovery.scope(card, stage, turn, plan)
            scope["session"] = session.get("id") or "legacy"
            draft = recovery.current_draft(drafts, key, scope)
            chat_available = (not self.tutor_command and stage in host_tutor.CHAT_STAGES and host_tutor.available(card))
            tutor_available = chat_available or (self.tutor_command and stage == "compare" and host_tutor.available(card))
            if form is None:
                if action in {"study", "question"} and query:
                    if parse_qs(query, keep_blank_values=True, max_num_fields=1) != {"version": [card["version"]]}:
                        raise ValueError("This link belongs to a different evidence version. Open the current finding from the study desk.")
                if action == "question" and chat_available:
                    tutor_draft = recovery.current_draft(drafts, recovery.tutor_key(key), scope)
                    return "page", views.chat_question(card, scope, tutor_draft, persist_drafts)
                if action == "study":
                    return "page", views.study(card, stage, last, due, turn, plans.get(key), draft, saved,
                                               persist_drafts, scope, drafts, bool(self.tutor_command))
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
                or scope["plan"] != form.get("occurrence", "")
                or form.get("session", scope["session"]) != scope["session"]
            ):
                raise ValueError(
                    "This exercise has changed. Reopen the finding to use the current question and evidence."
                )
            if action == "tutor":
                if not tutor_available or form.get("session") != scope["session"]:
                    raise ValueError("Tutoring is unavailable for this exercise.")
                slot = recovery.tutor_key(key)
                tutor_draft = recovery.current_draft(drafts, slot, scope)
                revision_matches = form.get("draft_revision", "") == tutor_draft.get("revision", "")
                data, payload = host_tutor.packet(card, form, lessons.certificate_value, chat=not self.tutor_command)
                if tutor_result is not None:
                    if tutor_result[0] and revision_matches:
                        recovery.update_draft(drafts, slot, scope, dict(form, answer="", number=""))
                        self.store(directory, session, saved, drafts)
                    return "page", views.study(card, stage, last, due, turn, plans.get(key), draft, saved,
                                               persist_drafts, scope, drafts, True, tutor_result)
                if not revision_matches:
                    raise ValueError("A tutor draft changed in another tab. Reopen this question to recover it.")
                if not self.tutor_command:
                    if "send" in form:
                        raise ValueError("Share this question by pasting it into your research chat.")
                    return "page", views.chat_preview(card, payload)
                context = (key, scope, tutor_draft.get("revision", ""), hashlib.sha256(payload).digest())
                if form.get("send") is None:
                    if len(self.tutor_previews) >= 16:
                        self.tutor_previews.pop(next(iter(self.tutor_previews)))
                    token = secrets.token_urlsafe(24)
                    self.tutor_previews[token] = (time.monotonic() + 600, context)
                    return "page", views.tutor_preview(
                        card, scope, data, payload, token, Path(self.tutor_command[0]).name, tutor_draft
                    )
                expires, preview = self.tutor_previews.pop(form["send"], (0, None))
                if expires < time.monotonic() or preview != context:
                    raise ValueError("Review the current question and evidence before sharing them.")
                return "tutor", (data, payload)
            revision = None
            if action == "draft" and form.get("draft_tutor") == "yes":
                question, field = form.get("answer", ""), form.get("number", "")
                if (not tutor_available or len(field) > 256
                    or len(question) > host_tutor.QUESTION_LIMIT):
                    raise ValueError("This tutor draft is unavailable for the current evidence.")
                revision = recovery.update_draft(
                    drafts, recovery.tutor_key(key), scope, form,
                    answer_limit=host_tutor.QUESTION_LIMIT, number_limit=256,
                )
            elif action == "draft" and stage == "compare":
                focus = form.get("draft_focus")
                lessons.revision_prompt(card, last, focus)
                revision = recovery.update_draft(drafts, recovery.revision_key(key, focus), scope, form)
            elif action == "draft" and stage in recovery.QUESTION_STAGES:
                revision = recovery.update_draft(drafts, key, scope, form)
            elif action == "schedule":
                recovery.update_plan(action, form, card, plans, stage, now)
                if drafts.get(key, {}).get("stage") == "repeat":
                    drafts.pop(key)
            elif action == "answer" and stage in recovery.QUESTION_STAGES:
                if "draft_revision" in form and form["draft_revision"] != draft.get("revision", ""):
                    raise ValueError("A draft changed in another tab. Reopen this question to recover it.")
                lessons.record_response(card, events, stage, form, now, last)
                recovery.discard_lesson(drafts, key)
            elif action == "revise" and stage == "compare":
                slot = recovery.revision_key(key, form.get("focus"))
                revision_draft = recovery.current_draft(drafts, slot, scope)
                if "draft_revision" in form and form["draft_revision"] != revision_draft.get("revision", ""):
                    raise ValueError("A draft changed in another tab. Reopen this question to recover it.")
                lessons.record_tutor_revision(card, events, last, form, now)
                recovery.discard_lesson(drafts, key)
            elif action == "reflect" and form.get("rating") == "retry_transfer" and (
                stage == "followup" or (stage == "compare" and last["stage"] == "followup")
            ):
                last.update(reflection="retry_transfer", reviewed_at=now)
                recovery.discard_lesson(drafts, key)
            elif action == "reflect" and stage == "compare" and form.get("rating") in {"revisit", "ready", "followup"}:
                rating = form["rating"]
                if rating == "followup" and (last["stage"] != "transfer" or not lessons.followup(card, last)):
                    raise ValueError("There is no follow-up for this response.")
                if last.get("numeric_match") is False and rating == "ready":
                    raise ValueError("Try the calculation again before completing this exercise.")
                last.update(reflection=rating, reviewed_at=now)
                recovery.discard_lesson(drafts, key)
                if last["stage"] == "repeat" and plan and rating == "ready":
                    recovery.advance(plan, now)
            else:
                raise ValueError("This action is unavailable for the current exercise.")
            # Reject an outdated answer if registered evidence changed during the operation.
            refreshed = lessons.catalog(self.run)[1].get(key)
            if not refreshed or refreshed["version"] != card["version"]:
                raise ValueError(
                    "The evidence changed while you were responding. Reopen the current finding."
                )
            self.store(directory, session, saved, drafts)
            if revision is not None:
                return "draft", json.dumps({"revision": revision})
            return "redirect", "study/" + key

    @staticmethod
    def new_session():
        return {"format": 1, "id": recovery.token(), "responses": [], "plans": {}}

    def store(self, directory, session, saved, drafts):
        if saved:
            if session.get("persist_drafts"):
                session["drafts"] = drafts
            self.persist(directory, session)
        else:
            self.memory = session
        if not saved or not session.get("persist_drafts"):
            self.local_drafts = drafts

    @staticmethod
    def persist(directory, session):
        practice.remove_file(directory, practice.STAGING)
        practice.save_session(directory, session)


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
            if not post and path in {"study.css", "study_drafts.js", "mark.svg"}:
                root = Path(__file__).resolve().parent
                resource = root.parent / "docs/media/mark.svg" if path == "mark.svg" else root / path
                mime = {"study.css": "text/css", "study_drafts.js": "text/javascript",
                        "mark.svg": "image/svg+xml"}[path]
                body = resource.read_bytes()
            else:
                observed = {} if not post or path.startswith("tutor/") else None
                kind, value = self.server.desk.request(path, form, observed=observed)
                if kind == "redirect":
                    code, body = 303, b""
                    extra["Location"] = prefix + value
                elif kind == "checkpoint":
                    mime, body = "text/plain", value.encode()
                elif kind == "draft":
                    mime, body = "application/json", value.encode()
                elif kind == "export":
                    mime, body = "application/json", value.encode()
                    extra["Content-Disposition"] = 'attachment; filename="x-factor-study-history.json"'
                else:
                    token = live_version(observed) if observed else ""
                    body = views.page(prefix, *value, path=path, checkpoint=token).encode()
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
            "default-src 'none'; base-uri 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'",
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(run, port=0, clock=time.time, tutor_command=None):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.prefix = "/" + secrets.token_urlsafe(24) + "/"
    server.desk = Desk(run, clock, tutor_command)
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Research run with committed state.json")
    parser.add_argument("--port", type=int, default=0, help="Local port (default: choose an available port)")
    window = parser.add_mutually_exclusive_group()
    window.add_argument("--open", action="store_true", help="Open or reuse the local Study window")
    window.add_argument("--stop", action="store_true", help="Stop the automatically opened Study server")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--attempt", type=int, help="Open this checked attempt at its current evidence version")
    selection.add_argument("--claim", help="Open this supplementary claim receipt at its current evidence version")
    parser.add_argument("--tutor-command", nargs=argparse.REMAINDER, metavar="COMMAND",
                        help="Trusted project tutor command and arguments, placed last")
    args = parser.parse_args(argv)
    if (args.open or args.stop) and (args.port or args.tutor_command is not None):
        parser.error("Custom ports and tutor commands use foreground Study.")
    if args.stop and (args.attempt is not None or args.claim is not None):
        parser.error("--stop applies to the entire run.")
    try:
        args.run = xfactor.existing_run(args.run, require_checkpoint=not args.stop)
    except argparse.ArgumentTypeError as exc:
        parser.error(str(exc))
    if args.stop:
        from integrations.study_launcher import announce
        if not announce(args.run, "stop"):
            parser.exit(1)
        return
    if args.tutor_command == []:
        parser.error("--tutor-command requires a trusted executable.")
    target = ""
    if args.attempt is not None or args.claim is not None:
        key = str(args.attempt) if args.attempt is not None else args.claim
        card = lessons.catalog(args.run)[1].get(key)
        if not card or (args.claim is not None) != (card["scope"] == "Supplementary claim"):
            parser.error("The selected finding has no current checked evidence. Open the run's study desk to see available findings.")
        target = views.finding_path(card)
    if args.open:
        from integrations.study_launcher import announce
        if not announce(args.run, "open", target):
            parser.exit(1)
        return
    try:
        listener = serve(args.run, args.port, tutor_command=args.tutor_command)
    except OSError as exc:
        parser.exit(
            1,
            f"Could not open the local study server: {exc}. "
            "For a read-only lesson, use python3 integrations/notebook.py RUN --output notebook.html.\n",
        )
    with listener as server:
        print(f"Open http://127.0.0.1:{server.server_port}{server.prefix}{target}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

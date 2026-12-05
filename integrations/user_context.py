"""Run-local notes from a researcher. These do not change the scientific record."""
import hashlib
import os
import stat
import unicodedata

from integrations.observations import PAGE_CHARS, positive_int


NOTE_BYTES = 256 * 1024
TOTAL_BYTES = 1024 * 1024
INLINE_BYTES = 8 * 1024
INLINE_TOTAL = 16 * 1024
PREVIEW_CHARS = 256
MAX_NOTES = 16


def from_file(path):
    # Reject FIFOs and devices without waiting on them.
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise ValueError("Context must come from a regular UTF-8 text file.")
        data = source.read(NOTE_BYTES + 1)
    if len(data) > NOTE_BYTES:
        raise ValueError("One context note can contain at most 256 KiB of UTF-8 text.")
    text = data.decode("utf-8")
    validate(text)
    return text


def validate(text):
    raw = text.encode("utf-8")
    if len(raw) > NOTE_BYTES:
        raise ValueError("One context note can contain at most 256 KiB of UTF-8 text.")
    if not text.strip() or any(unicodedata.category(c) == "Cc" and c not in "\r\n\t" for c in text):
        raise ValueError("Supply nonempty context as readable UTF-8 text.")
    return raw


PENDING_REVIEW = "A later researcher note may change the interpretation of this submission. Review it in the source run and submit a finding that accounts for it."


def affects(state, attempt):
    """The certificate can still check against its inputs while its interpretation awaits review."""
    if not attempt:
        return False
    for note in state.get("user_context", []):
        target = note.get("applies_to_attempt")
        if target is not None:
            if target == attempt:
                return True
        elif note["after_attempt"] >= attempt:
            return True
        elif (note.get("pending_request_id")
              and state["history"][attempt - 1]["response"].get("request_id") == note["pending_request_id"]):
            return True
    return False


def add(state, text, *, attempt=None, pending_request_id=None):
    raw = validate(text)
    if attempt is not None and not 1 <= attempt <= len(state["history"]):
        raise ValueError("Choose an existing research attempt for the context note.")
    scope = {"applies_to_attempt": attempt} if attempt is not None else {}
    notes = state.get("user_context", [])
    digest = hashlib.sha256(raw).hexdigest()
    for note in notes:
        if note["text"] == text and note.get("applies_to_attempt") == attempt:
            return dict(id=digest, added=False, after_attempt=note["after_attempt"], **scope)
    if state["status"] != "active":
        raise ValueError("New context requires an active run. Current status: " + state["status"])
    if len(notes) >= MAX_NOTES or sum(byte_count(n) for n in notes) + len(raw) > TOTAL_BYTES:
        raise ValueError("A run can carry up to 16 context notes totaling 1 MiB.")
    after = len(state["history"])
    note = dict(text=text, after_attempt=after, sha256=digest, utf8_bytes=len(raw), **scope)
    if pending_request_id and attempt is None:
        note["pending_request_id"] = pending_request_id
    state.setdefault("user_context", []).append(note)
    return dict(id=digest, added=True, after_attempt=after, **scope)


def byte_count(note):
    if "utf8_bytes" in note:
        return note["utf8_bytes"]
    return len(note["text"].encode("utf-8"))  # Older inline notes lack a size and digest.


def project(state):
    """Keep old inline packets compatible and describe long snapshots by content identity."""
    result = []
    remaining = INLINE_TOTAL
    for number, note in enumerate(state.get("user_context", []), 1):
        text = note["text"]
        size = byte_count(note)
        if size <= min(INLINE_BYTES, remaining):
            remaining -= size
            result.append(dict(text=text, after_attempt=note["after_attempt"]))
        else:
            result.append(dict(context_note=number, after_attempt=note["after_attempt"],
                               preview=text[:PREVIEW_CHARS], utf8_bytes=size,
                               pages=(len(text) + PAGE_CHARS - 1) // PAGE_CHARS,
                               sha256=note.get("sha256") or hashlib.sha256(text.encode("utf-8")).hexdigest()))
        if "applies_to_attempt" in note:
            result[-1]["applies_to_attempt"] = note["applies_to_attempt"]
    return result or None


def read_page(state, packet, query):
    if query.keys() != {"context_note", "page"} or not all(map(positive_int, query.values())):
        raise ValueError("Use a positive context_note and page from the request.")
    number, page = query["context_note"], query["page"]
    notes = packet.get("user_context", [])
    if number > len(notes) or notes[number - 1].get("context_note") != number:
        raise ValueError("This request did not offer that context note for paging.")
    preview = notes[number - 1]
    if page > preview["pages"]:
        raise ValueError(f"Context note page out of range (1–{preview['pages']}).")
    text = state["user_context"][number - 1]["text"]
    start = (page - 1) * PAGE_CHARS
    return dict(context_note=number, page=page, pages=preview["pages"], sha256=preview["sha256"],
                text=text[start:start + PAGE_CHARS])

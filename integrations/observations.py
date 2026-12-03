"""Present saved research tool output within the model's context budget."""
import json

PAGE_CHARS = 4096
INLINE_CHARS = 2048
PREVIEW_CHARS = 512
CATALOG_ENTRIES = 8


def original(entry):
    check = entry["check"]
    if "tool_call" in entry["response"] and not check.get("observation_replay"):
        return check.get("observation")
    return None


def as_json(observation):
    return json.dumps(observation, ensure_ascii=True, separators=(",", ":"))


def project(entry, check, attempt, latest):
    """Keep the durable record intact while bounding the copy sent to a model."""
    if check.get("observation_replay"):
        if latest:
            return check
        return {key: value for key, value in check.items() if key != "observation"}
    observation = original(entry)
    if observation is None or "observation" not in check:
        return check
    text = as_json(observation)
    if len(text) <= INLINE_CHARS:
        return check
    summary = {"attempt": attempt, "json_chars": len(text), "preview": text[:PREVIEW_CHARS],
               "pages": (len(text) + PAGE_CHARS - 1) // PAGE_CHARS}
    return dict(check, observation=summary, observation_is_summary=True)


def catalog(history, page):
    """List original tool attempts from newest to oldest."""
    attempts = [index + 1 for index in reversed(range(len(history))) if original(history[index]) is not None]
    start = (page - 1) * CATALOG_ENTRIES
    return {"attempts": attempts[start:start + CATALOG_ENTRIES], "catalog_page": page,
            "catalog_pages": (len(attempts) + CATALOG_ENTRIES - 1) // CATALOG_ENTRIES}


def capability(config, history):
    first = catalog(history, 1)
    if first["attempts"]:
        name = "read_observation"
        configured = config.get("capabilities", {})
        suffix = 1
        while name in configured:
            suffix += 1
            name = f"read_observation_{suffix}"
        return dict(first, tool=name)


def read(history, query):
    """Read an indexed observation from this run, with no path inputs."""
    def positive_int(value):
        return type(value) is int and value > 0

    if query.keys() == {"catalog_page"} and positive_int(query["catalog_page"]):
        page = query["catalog_page"]
        result = catalog(history, page)
        if result["attempts"]:
            return result
        raise ValueError("observation catalog page out of range")
    if query.keys() != {"attempt", "page"} or not all(map(positive_int, query.values())):
        raise ValueError("use positive integer attempt and page, or catalog_page")
    attempt, page = query["attempt"], query["page"]
    item = original(history[attempt - 1]) if attempt <= len(history) else None
    if item is None:
        raise ValueError("no original tool observation at that attempt")
    text = as_json(item)
    pages = (len(text) + PAGE_CHARS - 1) // PAGE_CHARS
    if page > pages:
        raise ValueError(f"observation page out of range (1–{pages})")
    start = (page - 1) * PAGE_CHARS
    return {"attempt": attempt, "page": page, "pages": pages, "json_text": text[start:start + PAGE_CHARS]}

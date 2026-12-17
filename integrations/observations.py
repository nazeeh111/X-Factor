"""Recall saved research data within the model's context budget."""
import hashlib
import json
import unicodedata

PAGE_CHARS = 4096
INLINE_CHARS = 2048
PREVIEW_CHARS = 512
CATALOG_ENTRIES = 8
RECORD_PREVIEW = 96
SEARCH_CHARS = 160


def receipt_fields(objective, attempt, response, status, check, recheck):
    """The shared wire fields. Only the caller can establish their current validity."""
    data = dict(objective=objective, attempt=attempt, request_id=response["request_id"],
                certificate=response["certificate"], evidence_status=status, effective_check=check)
    if recheck is not None:
        data["recheck"] = recheck
    return data


def original(entry):
    check = entry["check"]
    if "tool_call" in entry["response"] and not check.get("observation_replay"):
        return check.get("observation")
    return None


def as_json(observation, *, sort_keys=False):
    return json.dumps(observation, ensure_ascii=True, separators=(",", ":"), sort_keys=sort_keys)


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


def is_record(entry):
    return not (entry["check"].get("observation_replay") or entry.get("origin") == "invalid model output")


def latest_record(history):
    return next((attempt for attempt in range(len(history), 0, -1) if is_record(history[attempt - 1])), None)


def capability(config):
    name = "read_observation"
    configured = config.get("capabilities", {})
    suffix = 1
    while name in configured:
        suffix += 1
        name = f"read_observation_{suffix}"
    return name


def positive_int(value):
    return type(value) is int and value > 0


def page_json(value, page, **identity):
    content = as_json(value)
    pages = (len(content) + PAGE_CHARS - 1) // PAGE_CHARS
    if page > pages:
        kind = "record" if "record" in identity else "observation"
        raise ValueError(f"{kind} page out of range (1–{pages})")
    start = (page - 1) * PAGE_CHARS
    result = dict(identity, page=page, pages=pages, json_text=content[start:start + PAGE_CHARS])
    if "record" in identity and pages > 1:
        result["sha256"] = hashlib.sha256(content.encode("ascii")).hexdigest()
    return result


def read(history, query):
    """Read an indexed observation from this run, with no path inputs."""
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
    result = page_json(item, page, attempt=attempt)
    if history[attempt - 1]["check"].get("bound_verifier_sha256"):
        result["evidence_status"] = "historical_probe"
    return result


def text_fields(mapping, *keys):
    return {key: mapping[key] for key in keys if isinstance(mapping.get(key), str)}


def decisions(entry):
    pathway = entry.get("research", {}).get("pathway", {})
    if not pathway:
        return {}
    result = text_fields(pathway, "mode", "previous", "trigger", "rationale", "next_test")
    result["evidence"] = [ref for ref in pathway.get("evidence", []) if type(ref) in (str, int)]
    return result


def usable_premises(value):
    """Require a stated condition; named numeric and boolean settings can qualify a result."""
    pending = [(value, False)]
    while pending:
        item, named = pending.pop()
        if isinstance(item, dict) and item and all(isinstance(key, str) and key.strip() for key in item):
            pending.extend((member, True) for member in item.values())
        elif isinstance(item, list) and item:
            pending.extend((member, named) for member in item)
        elif isinstance(item, str) and item.strip():
            continue
        elif not (named and type(item) in (bool, float, int)):
            return False
    return True


def premise_preview(check):
    """Expose short premises inline and identify the exact longer value in the record."""
    if check.get("status") == "conditional" and not usable_premises(check.get("assumptions")):
        return {"assumptions_unrecorded": True}
    if "assumptions" not in check:
        return {}
    text = json.dumps(check["assumptions"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if len(text) <= 1000:
        return {"assumptions": check["assumptions"]}
    return {"assumptions_preview": text[:1000],
            "assumptions_sha256": hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()}


def qualification_preview(check):
    result = premise_preview(check)
    if check.get("status") == "conditional":
        detail = check.get("detail", "")
        result["recorded_detail"] = detail[:PREVIEW_CHARS]
        if len(detail) > PREVIEW_CHARS:
            result["recorded_detail_sha256"] = hashlib.sha256(detail.encode("utf-8", "surrogatepass")).hexdigest()
    return result


def assessment(check):
    result = text_fields(check, "status", "detail", "verified_claim", "verifier_scope")
    if "assumptions" in check:
        result["assumptions"] = check["assumptions"]
    if check.get("status") == "conditional" and not usable_premises(check.get("assumptions")):
        result["assumptions_unrecorded"] = True
    if check.get("needs_recheck") is True:
        result["needs_recheck"] = True
    return result


def assessment_preview(check):
    preview = dict(check)
    preview.pop("assumptions", None)
    preview.update(premise_preview(check))
    if preview.get("verified_claim") and check.get("status") != "conditional":
        preview.pop("detail", None)
    for field in ("detail", "verified_claim"):
        if len(preview.get(field, "")) > PREVIEW_CHARS:
            preview[field] = preview[field][:PREVIEW_CHARS]
            preview[field + "_is_preview"] = True
    return preview


def search_text(value):
    return unicodedata.normalize("NFC", value).casefold()


def record_catalog(history, page, search, saved_check):
    terms = search_text(search).split()
    matches = 0
    results = []
    start = (page - 1) * CATALOG_ENTRIES
    for attempt in range(len(history), 0, -1):
        entry = history[attempt - 1]
        if not is_record(entry):
            continue
        response = entry["response"]
        check, _ = saved_check(attempt)
        check_text = text_fields(check, "verified_claim", "detail")
        finding = check_text.get("verified_claim") or check_text["detail"]
        if terms:
            fields = text_fields(response, "strategy", "claim", "next_action")
            pathway = text_fields(decisions(entry), "mode", "trigger", "rationale", "next_test")
            contents = [*fields.values(), *pathway.values(), *check_text.values()]
            if "assumptions" in check:
                contents.append(json.dumps(check["assumptions"], ensure_ascii=False))
            haystack = search_text("\n".join(contents))
            if not all(term in haystack for term in terms):
                continue
        if start <= matches < start + CATALOG_ENTRIES:
            results.append(dict(attempt=attempt, strategy=response["strategy"][:RECORD_PREVIEW],
                                finding=finding[:RECORD_PREVIEW], recorded_status=check["status"],
                                has_certificate=response.get("certificate") is not None))
        matches += 1
    pages = (matches + CATALOG_ENTRIES - 1) // CATALOG_ENTRIES
    if page > max(1, pages):
        raise ValueError("attempt catalog page out of range")
    return {"records": results, "records_page": page, "records_pages": pages}


def read_record(state, query, saved_check, effective_check):
    """Expose scientific records and exact certificate values, without filesystem input."""
    history = state["history"]
    if query.keys() in ({"records_page"}, {"records_page", "search"}):
        page = query["records_page"]
        search = query.get("search", "")
        if not positive_int(page) or ("search" in query and (
                not isinstance(search, str) or not search.strip() or len(search) > SEARCH_CHARS)):
            raise ValueError("use a positive records_page and optionally 1–160 characters of search text")
        return record_catalog(history, page, search, saved_check)
    if (query.keys() != {"attempt", "page", "record"}
            or not positive_int(query["attempt"]) or not positive_int(query["page"])
            or query["record"] not in ("attempt", "certificate")):
        raise ValueError("use positive integer attempt and page and record 'attempt' or 'certificate'")
    attempt, page, kind = query["attempt"], query["page"], query["record"]
    if attempt > len(history) or not is_record(history[attempt - 1]):
        raise ValueError("no scientific record at that attempt")
    entry = history[attempt - 1]
    response = entry["response"]
    if kind == "certificate":
        certificate = response.get("certificate")
        if certificate is None:
            raise ValueError("no certificate at that attempt")
        result = page_json(certificate, page, attempt=attempt, record=kind)
        if page == 1:
            effective = assessment(effective_check(attempt))
            original = assessment(entry["check"])
            result["effective_check"] = assessment_preview(effective)
            if as_json(effective, sort_keys=True) != as_json(original, sort_keys=True):
                result["recorded_check"] = assessment_preview(original)
        return result
    value = text_fields(response, "request_id", "strategy", "claim", "next_action")
    value["has_certificate"] = response.get("certificate") is not None
    value["sources"] = [text_fields(source, "url", "title", "version", "accessed_on", "observation")
                        if isinstance(source, dict) else source for source in response.get("sources", [])
                        if isinstance(source, (dict, str))]
    pathway = decisions(entry)
    if pathway:
        value["pathway"] = pathway
    value["recorded_check"] = assessment(entry["check"])
    value["effective_check"] = assessment(effective_check(attempt))
    latest = next((r["check"] for r in reversed(state.get("rechecks", [])) if r["attempt"] == attempt), None)
    if latest is not None:
        last = assessment(latest)
        identity = as_json(last, sort_keys=True)
        if all(identity != as_json(value[field], sort_keys=True)
               for field in ("recorded_check", "effective_check")):
            value["last_recorded_check"] = last
    return page_json(value, page, attempt=attempt, record=kind)

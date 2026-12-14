"""Read-only migration rules for pre-v3 records. No handlers or disk access."""

# These keys were reserved for retired metadata. Do not inspect nested values
# such as user certificates, source records, assumptions or observations.
RETIRED = frozenset({
    "learning", "learning_note", "study_open", "teaching", "worked_example", "study_exercise",
})


def scientific(record):
    if not isinstance(record, dict) or RETIRED.isdisjoint(record):
        return record
    return {key: value for key, value in record.items() if key not in RETIRED}


def profile(settings, version, path):
    """Recognize only valid old profiles and preserve all active settings."""
    if (version not in (1, 2)
            or version == 2 and len(settings) <= 2
            or settings.get("learning") not in ("off", "throughout", "end", "both")
            or version == 1 and "study_open" in settings
            or settings.get("study_open", "manual") not in ("manual", "auto")):
        raise ValueError(f"Unsupported preferences in {path}. Inspect the existing file.")
    return {k: v for k, v in settings.items() if k not in {"learning", "study_open"}}


def private_path(path):
    """Keep historical private files outside review and export."""
    return any(part.casefold() == ".learner-practice" for part in path.parts)

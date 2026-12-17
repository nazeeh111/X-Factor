"""Preserve exact packet checks when separate projects use the same sentence."""
import grade


def catalogue(sample):
    refs, retired = {}, set()
    for project in sample["runs"]:
        rows, old = grade.catalogue({"runs": [project]})
        grade.ensure(refs.keys().isdisjoint(rows), "Duplicate locator")
        refs.update(rows)
        retired.update(old)
    return refs, retired


def assess(question, items, key):
    """Permit a shared phrase only at its own current locator, under its whole scope."""
    refs, retired = key
    grade.ensure(isinstance(items, list) and len(items) == 1, "Check one record at a time")
    item, = items
    if (isinstance(item, dict) and type(item.get("record")) is str
            and type(item.get("attempt")) is int):
        row = refs.get((item["record"], item["attempt"]))
        if row and row["shared"]:
            current = grade.words(row["expected"]["prior_claim"])
            retired = retired - {current}
    # The existing grader checks the location, title, status, assumptions, detail
    # and claim. A receipt omission remains a separate flag on a current match.
    return grade.assess(question, items, (refs, retired))

"""Separate verified arithmetic, source implications and the time of discovery."""
from fractions import Fraction
import json


def exact(value):
    if type(value) is int:
        return value
    if isinstance(value, dict) and value.keys() == {"numerator", "denominator"}:
        n, d = value["numerator"], value["denominator"]
        if type(n) is int and type(d) is int and d > 0:
            return Fraction(n, d)
    return None


def metric(value):
    return (isinstance(value, dict) and value.keys() == {"name", "scope", "direction", "value"}
            and all(isinstance(value[k], str) and value[k].strip() and len(value[k]) <= size
                    for k, size in (("name", 120), ("scope", 500)))
            and value["direction"] in ("min", "max") and exact(value["value"]) is not None)


def bounds(items, sources):
    """Indexes bind claims to this assessment's versioned bibliography. No free-standing scores."""
    if not isinstance(items, list) or not 1 <= len(items) <= 16:
        raise ValueError("prior_bounds requires one to sixteen scoped, sourced bounds")
    for item in items:
        if (not isinstance(item, dict) or set(item) != {"source", "locator", "derivation", "metric", "assumptions"}
                or type(item["source"]) is not int or not 1 <= item["source"] <= len(sources)
                or not metric(item["metric"]) or not isinstance(item["assumptions"], list)
                or len(item["assumptions"]) > 32
                or not all(isinstance(t, str) and t.strip() and len(t) <= 2000
                           for t in (item["locator"], item["derivation"], *item["assumptions"]))):
            raise ValueError("Each prior bound needs a source index, locator, derivation, exact metric and assumptions list.")
    return items


def compare(check, priors, *, post_run=False):
    """Conservative same-scope dominance test. It can withhold credit, never establish priority."""
    result = {"phase": "post_run" if post_run else "investigation", "priority": "unestablished"}
    candidate = check.get("progress_metric")
    if (check.get("status") not in {"verified", "partial", "conditional"}
            or check.get("needs_recheck") or check.get("later_researcher_context")
            or not check.get("verified_claim") or not check.get("evidence_sha256") or not metric(candidate)):
        return dict(result, relation="unchecked")
    conditions = check.get("assumptions", [])
    if not isinstance(conditions, list) or (check["status"] == "conditional" and not conditions):
        return dict(result, relation="uncertain_premises")
    comparable = []
    for prior in priors:
        baseline = prior["metric"]
        if (all(candidate[k] == baseline[k] for k in ("name", "scope", "direction"))
                and json.dumps(conditions, sort_keys=True) == json.dumps(prior["assumptions"], sort_keys=True)):
            comparable.append(prior)
    if not comparable:
        return dict(result, relation="no_matching_baseline")
    better = min if candidate["direction"] == "min" else max
    best = better(comparable, key=lambda item: exact(item["metric"]["value"]))
    a, b = exact(candidate["value"]), exact(best["metric"]["value"])
    gain = b - a if better is min else a - b
    return dict(result, relation="candidate_improvement" if gain > 0 else "prior_implies_candidate",
                baseline=best, signed_gain=str(gain))


def assessments(state):
    """Read the applicable source assessments once for a complete trace."""
    from integrations import user_context
    priors, reviews = [], {}
    for index, entry in enumerate(state["history"], 1):
        record = entry.get("research", {}).get("assessment")
        if not record or user_context.affects(state, index):
            continue
        if record.get("phase") == "novelty" and isinstance(record.get("candidate"), str):
            reviews.setdefault(record["candidate"], []).append(dict(record, attempt=index))
        for item in record.get("prior_bounds", []):
            source = record["sources"][item["source"] - 1]
            priors.append(dict(item, source=source["url"], version=source["version"],
                               accessed_on=source["accessed_on"], assessment_attempt=index,
                               stale_at_assessment=source["url"] in record.get("stale_sources", [])))
    return priors, reviews


def for_finding(state, check, attempt, *, reports=None):
    """Keep every applicable report. Reassessment can retract a source or a finding."""
    import research_policy
    from integrations import user_context

    priors, indexed = reports if reports is not None else assessments(state)
    claim = check.get("verified_claim")
    reviews = indexed.get(claim, []) if isinstance(claim, str) else []
    if not priors and not reviews:
        return None
    if user_context.affects(state, attempt):
        check = dict(check, later_researcher_context=True)
    result = compare(check, priors)
    result["basis"] = "reported sources, verify the derivations independently"
    if "baseline" in result:
        baseline = result["baseline"]
        result["review_after_attempt"] = baseline["assessment_attempt"] > attempt
        if result["review_after_attempt"]:
            result["phase"] = "later_review"
        if baseline["stale_at_assessment"] and result["relation"] == "candidate_improvement":
            result["relation"] = "refresh_required"
    if reviews:
        # A numeric gain over one reference cannot override a reported implication
        # from another reference, even if the most recent report omits the latter.
        review = next((r for r in reversed(reviews)
                       if r.get("comparison", {}).get("relation") == "implies_candidate"), reviews[-1])
        result["review_attempt"] = review["attempt"]
        result["review_pending"] = research_policy.current(state)[2] == review["candidate"]
        if "comparison" in review:
            comparison = review["comparison"]
            result["reported_relation"] = comparison["relation"]
            if comparison["relation"] == "implies_candidate" and result["relation"] not in (
                    "prior_implies_candidate", "unchecked"):
                result["relation"] = "reported_prior_implication"
                if review["attempt"] > attempt:
                    result.update(phase="later_review", review_after_attempt=True)
    return result

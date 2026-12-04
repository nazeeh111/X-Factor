"""Retrieve scoped historical findings for an active research question."""
import re
from bisect import bisect_left
from collections import Counter

WORD = re.compile(r"[^\W_]+")
STOPWORDS = {
    "a", "an", "the", "of", "on", "to", "for", "and", "in", "is", "what",
    "find", "prove", "determine", "problem", "show", "with", "that", "this",
}


def terms(text):
    return set(WORD.findall(text.casefold())) - STOPWORDS


SUPPORTED = {"partial", "conditional", "verified"}
# A second matching word supports transfer only when it identifies something about the subject.
FUNCTION_WORDS = set("at by from into as when where how who which why can could does do did may "
                     "would should will be been was were are has have had an any its their these those".split())
DIAGNOSTIC_GENERIC = FUNCTION_WORDS | set("failed failure rejected invalid error unresolved check checked "
                                          "candidate certificate attempt method test result construct study "
                                          "investigate evaluate analyze compute classify understand".split())


def registered(check, config):
    hashes = check.get("evidence_sha256")
    files = config.get("evidence_files", [])
    if not isinstance(files, list) or not all(isinstance(name, str) for name in files):
        return False
    return isinstance(hashes, dict) and bool(hashes) and set(hashes) == set(files) and all(
        isinstance(name, str) and name and isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest)
        for name, digest in hashes.items()
    )


def checked_attempts(peer):
    """Yield the last saved check; retain a locator when a registered finding lost support."""
    history = peer["history"]
    revisions = peer.get("configuration_history", []) + [peer]
    boundaries = [item.get("attempts") for item in revisions[:-1]] if peer.get("rechecks") else []
    known_boundaries = all(type(n) is int and n >= 0 for n in boundaries)

    def configuration(revision):
        if type(revision) is int and 0 <= revision < len(revisions):
            return revisions[revision].get("config", {})
        return {}

    latest = {}
    supported = {}
    for position, record in enumerate(peer.get("rechecks", []), 1):
        number = record["attempt"]
        if type(number) is not int or not 1 <= number <= len(history):
            continue
        earlier = latest.get(number)
        if earlier:
            _, prior, revision = earlier
        else:
            prior = history[number - 1]["check"]
            revision = bisect_left(boundaries, number) if known_boundaries else None
        if prior["status"] in SUPPORTED:
            supported[number] = prior, revision
        latest[number] = position, record["check"], record.get("revision")
    for number, attempt in enumerate(history, 1):
        position, check, revision = latest.get(number, (None, attempt["check"], None))
        if check["status"] in SUPPORTED:
            yield number, attempt, check, None, None
            continue
        if check["status"] != "unresolved":
            continue
        if number in supported:
            prior, earlier_revision = supported[number]
            claim = prior.get("verified_claim")
            if (isinstance(claim, str) and claim.strip() and registered(prior, configuration(earlier_revision))
                    and registered(check, configuration(revision))):
                yield number, attempt, check, position, claim[:800]
                continue
        if "evidence_sha256" in check and registered(check, peer.get("config", {})):
            yield number, attempt, check, position, None


def historical_lead(path, objective, number, finding, status, sources, **scope):
    return {
        "objective": objective[:500], "prior_claim": finding, "attempt": number,
        "evidence": {"status": "unresolved", "historical_status": status,
                     "detail": "Historical checker finding. Recheck the certificate and assumptions for this objective."},
        "sources": sources[:4], "record": str(path), **scope,
    }


def related_findings(peers, objective, supplementary=None, attempt_receipt=None):
    query = terms(objective)
    if not query:
        return []
    candidates = []
    frequency = Counter()
    for path, peer in peers:
        try:
            goal = peer["objective"]
            # The ranker only uses terms shared with the query.
            shared_objective = query.intersection(WORD.findall(goal.casefold()))
            matches = []
            for number, attempt, check, recheck, retired in checked_attempts(peer):
                if retired is not None:
                    # Match on the checker's observations, never on an unchecked proposed method.
                    finding = check["detail"][:800]
                    shared = query & terms(finding + " " + retired)
                    if shared - FUNCTION_WORDS and len((shared | shared_objective) - FUNCTION_WORDS) >= 2:
                        lead = historical_lead(path, goal, number, finding, "unresolved", [],
                                               kind="withdrawn_finding", recheck=recheck)
                        lead["evidence"]["detail"] = (
                            "A registered recheck withdrew support for this candidate. Inspect the recorded "
                            "attempt, recheck and inputs before reusing the method for this objective."
                        )
                        matches.append((shared | shared_objective, lead))
                    continue
                if check["status"] == "unresolved":
                    response = attempt["response"]
                    if (attempt_receipt is None or response.get("certificate") is None or "tool_call" in response
                            or not shared_objective - DIAGNOSTIC_GENERIC):
                        continue
                    finding = check["detail"][:800]
                    finding_terms = terms(finding)
                    shared = query & finding_terms
                    # When the route is named in the goal, prefer an independent subject word as its anchor.
                    subject = terms(goal) - DIAGNOSTIC_GENERIC
                    anchors = subject - finding_terms or subject
                    if len(shared - DIAGNOSTIC_GENERIC) < 2 or not query & anchors:
                        continue
                    receipt = attempt_receipt(peer, number)
                    if receipt["evidence_status"] != "current" or receipt["effective_check"] != check:
                        continue
                    lead = historical_lead(path, goal, number, finding, "unresolved", [],
                                           kind="candidate_diagnostic", request_id=receipt["request_id"])
                    if recheck is not None:
                        lead["recheck"] = recheck
                    lead["evidence"]["detail"] = (
                        "The registered verifier returned this observation for the submitted certificate. "
                        "Inspect that attempt before drawing a conclusion about other candidates."
                    )
                    matches.append((shared | shared_objective, lead))
                    continue
                finding = (check.get("verified_claim") or check["detail"])[:800]
                shared = shared_objective | query.intersection(WORD.findall(finding.casefold()))
                if shared:
                    lead = historical_lead(path, goal, number, finding, check["status"],
                                           attempt["response"].get("sources", []))
                    matches.append((shared, lead))
            if not matches and shared_objective:
                last = peer["history"][-1]
                number = len(peer["history"])
                latest = next((r["check"] for r in reversed(peer.get("rechecks", []))
                               if r["attempt"] == number), last["check"])
                response = last["response"]
                if (latest["status"] != "unresolved" or
                        (response.get("certificate") is None and "tool_call" not in response
                         and not peer.get("config", {}).get("verifier") and "evidence_sha256" not in latest)):
                    lead = historical_lead(path, goal, number, latest["detail"][:800],
                                           latest["status"], response.get("sources", []))
                    matches.append((shared_objective, lead))
            if supplementary is not None:
                for shared, source, record in supplementary(path, peer, query):
                    check = record["check"]
                    lead = historical_lead(source, goal, record["attempt"], check["verified_claim"][:800],
                                           check["status"], [], scope=record["scope"],
                                           request_id=record["response"]["request_id"])
                    matches.append((shared | shared_objective, lead))
            if matches:
                frequency.update(set.union(*(row[0] for row in matches)))
                candidates.append((path, matches))
        except (KeyError, TypeError, AttributeError):
            continue

    def match_rank(match):
        # A ubiquitous search term should not outweigh a distinctive shared lemma.
        lead = match[1]
        return (sum(1 / frequency[word] for word in sorted(match[0])),
                lead["evidence"]["historical_status"] != "unresolved", lead["attempt"], "scope" in lead)

    ranked = []
    for path, matches in candidates:
        best = max(matches, key=match_rank)
        # On an equal topic score, direct checker wording can distinguish a diagnostic from a goal-only hit.
        best_score = match_rank(best)[0]
        if any(m[1].get("kind") == "candidate_diagnostic" and match_rank(m)[0] == best_score for m in matches):
            tied = (m for m in matches if match_rank(m)[0] == best_score)
            best = max(tied, key=lambda m: (len((query & terms(m[1]["prior_claim"])) - DIAGNOSTIC_GENERIC),
                                            match_rank(m)[1:]))
        ranked.append((match_rank(best)[:2], str(path), best[1], matches))
    ranked.sort(key=lambda row: row[:2], reverse=True)
    leads = [row[2] for row in ranked[:3]]
    if len(leads) == 3:
        return leads

    # With one or two peer winners, there is room for one distinct primary/supplementary pair.
    seen = {" ".join(lead["prior_claim"].casefold().split()) for lead in leads}
    companions = []
    for _, path, lead, matches in ranked:
        if lead["evidence"]["historical_status"] not in SUPPORTED:
            continue
        for match in matches:
            other = match[1]
            if (other["attempt"] == lead["attempt"] and ("scope" in other) != ("scope" in lead)
                    and other["evidence"]["historical_status"] in SUPPORTED
                    and (query & terms(other["prior_claim"])) - FUNCTION_WORDS
                    and " ".join(other["prior_claim"].casefold().split()) not in seen):
                companions.append((match_rank(match)[:2], path, other))
    if companions:
        leads.append(max(companions, key=lambda row: row[:2])[2])
    return leads

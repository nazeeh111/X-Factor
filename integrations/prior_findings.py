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
        elif check["status"] == "unresolved" and position is not None and registered(check, configuration(revision)):
            prior, earlier_revision = supported.get(number, ({}, None))
            claim = prior.get("verified_claim")
            if isinstance(claim, str) and claim.strip() and registered(prior, configuration(earlier_revision)):
                yield number, attempt, check, position, claim[:800]


def historical_lead(path, objective, number, finding, status, sources, **scope):
    return {
        "objective": objective[:500], "prior_claim": finding, "attempt": number,
        "evidence": {"status": "unresolved", "historical_status": status,
                     "detail": "Historical checker finding. Recheck the certificate and assumptions for this objective."},
        "sources": sources[:4], "record": str(path), **scope,
    }


def related_findings(peers, objective, supplementary=None):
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
                if recheck is not None:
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
                lead = historical_lead(path, goal, number, latest["detail"][:800],
                                       latest["status"], last["response"].get("sources", []))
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
    ranked = []
    for path, matches in candidates:
        # A ubiquitous search term should not outweigh a distinctive shared lemma.
        def score(match):
            return sum(1 / frequency[word] for word in sorted(match[0]))
        best = max(matches, key=lambda m: (score(m), m[1]["evidence"]["historical_status"] != "unresolved",
                                           m[1]["attempt"], "scope" in m[1]))
        lead = best[1]
        ranked.append((score(best), lead["evidence"]["historical_status"] != "unresolved", str(path), lead))
    return [row[-1] for row in sorted(ranked, key=lambda row: row[:3], reverse=True)[:3]]

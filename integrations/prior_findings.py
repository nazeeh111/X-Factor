"""Retrieve scoped historical findings for an active research question."""
import re
from collections import Counter

WORD = re.compile(r"[^\W_]+")
STOPWORDS = {
    "a", "an", "the", "of", "on", "to", "for", "and", "in", "is", "what",
    "find", "prove", "determine", "problem", "show", "with", "that", "this",
}


def terms(text):
    return set(WORD.findall(text.casefold())) - STOPWORDS


def checked_attempts(peer):
    # A later rejection supersedes an earlier positive check of the same candidate.
    rechecks = {r["attempt"]: r["check"] for r in peer.get("rechecks", [])}
    for number, attempt in enumerate(peer["history"], 1):
        check = rechecks.get(number, attempt["check"])
        if check["status"] in {"partial", "conditional", "verified"}:
            yield number, attempt, check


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
            for number, attempt, check in checked_attempts(peer):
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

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


def related_findings(peers, objective):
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
                    matches.append((shared, number, finding, check["status"], attempt["response"]))
            if not matches and shared_objective:
                last = peer["history"][-1]
                number = len(peer["history"])
                latest = next((r["check"] for r in reversed(peer.get("rechecks", []))
                               if r["attempt"] == number), last["check"])
                matches.append((shared_objective, number, latest["detail"][:800],
                                latest["status"], last["response"]))
            if matches:
                frequency.update(set.union(*(row[0] for row in matches)))
                candidates.append((path, goal, matches))
        except (KeyError, TypeError, AttributeError):
            continue
    ranked = []
    for path, goal, matches in candidates:
        # A ubiquitous search term should not outweigh a distinctive shared lemma.
        def score(match):
            return sum(1 / frequency[word] for word in sorted(match[0]))
        best = max(matches, key=lambda m: (score(m), m[1]))
        _, number, finding, status, response = best
        ranked.append((score(best), status != "unresolved", str(path), {
            "objective": goal[:500], "prior_claim": finding, "attempt": number,
            "evidence": {"status": "unresolved", "historical_status": status,
                         "detail": "Historical checker finding. Recheck the certificate and assumptions for this objective."},
            "sources": response.get("sources", [])[:4], "record": str(path),
        }))
    return [row[-1] for row in sorted(ranked, reverse=True)[:3]]

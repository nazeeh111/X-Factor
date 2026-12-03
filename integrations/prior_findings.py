"""Retrieve scoped historical findings for an active research question."""
import re
from collections import Counter


def terms(text):
    return set(re.findall(r"[^\W_]+", text.casefold())) - {
        "a", "an", "the", "of", "on", "to", "for", "and", "in", "is", "what",
        "find", "prove", "determine", "problem", "show", "with", "that", "this",
    }


def checked_attempts(peer):
    # A later rejection supersedes an earlier positive check of the same candidate.
    rechecks = {r["attempt"]: r["check"] for r in peer.get("rechecks", [])}
    for number, attempt in enumerate(peer["history"], 1):
        check = rechecks.get(number, attempt["check"])
        if check["status"] in {"partial", "conditional", "verified"}:
            yield number, attempt, check


def related_findings(peers, objective):
    query = terms(objective)
    candidates = []
    frequency = Counter()
    for path, peer in peers:
        try:
            goal = peer["objective"]
            vocabulary = terms(goal)
            matches = []
            for number, attempt, check in checked_attempts(peer):
                finding = (check.get("verified_claim") or check["detail"])[:800]
                shared = query & (vocabulary | terms(finding))
                if shared:
                    matches.append((shared, number, finding, check["status"], attempt["response"]))
            if not matches and (query & vocabulary):
                last = peer["history"][-1]
                number = len(peer["history"])
                latest = next((r["check"] for r in reversed(peer.get("rechecks", []))
                               if r["attempt"] == number), last["check"])
                matches.append((query & vocabulary, number, latest["detail"][:800],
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

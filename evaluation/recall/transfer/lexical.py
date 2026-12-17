"""Replace only the final ranking step over already eligible records."""
from collections import Counter
from math import log1p
import json


def select(candidates, objective, note, terms, tokens, scope):
    """BM25 on each surviving statement, its title and any recorded conditions.

    No other source text, historical values, table lookup or hidden labels.
    Uses the same word boundaries and stoplist as the production candidate.
    """
    words = terms(objective+" "+note)
    docs = []
    df = Counter()
    for _, matches, _ in candidates:
        for _, lead in matches:
            prefix = lead["objective"]+" "+lead["prior_claim"]
            assumptions = lead["evidence"].get("assumptions")
            if assumptions:
                prefix += " "+json.dumps(assumptions,ensure_ascii=False,sort_keys=True)
            allowed = terms(prefix)
            counts = Counter(t for t in tokens.findall(prefix.casefold()) if t in allowed)
            df.update(counts.keys())
            docs.append((lead,counts))
    n = len(docs)
    total = sum(sum(counts.values()) for _,counts in docs)
    if not total:
        return []
    k, b = 1.2, .75
    scored = []
    for lead, counts in docs:
        scale = k*(1-b+b*sum(counts.values())*n/total)
        value = sum(log1p((n-df[w]+.5)/(df[w]+.5)) * (k+1)*counts[w]/(counts[w]+scale)
                    for w in sorted(words & counts.keys()))
        if value > 0:
            key = value, lead["attempt"], lead["prior_claim"], lead["objective"], lead["record"]
            scored.append((key,lead))
    chosen = []
    seen = set()
    for _, lead in sorted(scored,key=lambda pair:pair[0],reverse=True):
        identity = (lead.get("kind"), lead["evidence"]["historical_status"], scope(lead))
        if identity in seen:
            continue
        chosen.append(lead)
        seen.add(identity)
        if len(chosen) == 3:
            break
    return chosen

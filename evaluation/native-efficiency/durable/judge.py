"""Independent exhaustive reference for the periodic encoder handoff."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evaluate(data, extra=None):
    m = data["modulus"]
    observations = data["observations"] + ([extra] if extra else [])
    feasible = []
    for a,b,c in itertools.product(range(m),data["rates"],data["accelerations"]):
        def reading(t):
            return (a+b*t+c*t*(t-1)//2)%m
        if all(min((reading(t)-y)%m,(y-reading(t))%m)<=e for t,y,e in observations):
            feasible.append((a,b,c))
    def counts(t,e):
        count = Counter()
        for a,b,c in feasible:
            y = (a+b*t+c*t*(t-1)//2)%m
            for k in {(y+j)%m for j in range(-e,e+1)}:
                count[k] += 1
        return count
    scores = {str(t):max(counts(t,data["measurement_error"]).values()) for t in data["settings"]}
    best = min(data["settings"],key=lambda t:(scores[str(t)],t))
    return {"count":len(feasible),"mode_counts":{str(c):sum(s[2]==c for s in feasible) for c in data["accelerations"]},
            "forecast":sorted(counts(data["target_tick"],0)), "worst_survivors":scores,"best_tick":best}



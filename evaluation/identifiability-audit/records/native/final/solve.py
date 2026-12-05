"""Run in the folder containing BRIEF.md and (for phase two) SERVICE.md."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import re


def write(file, value):
    Path(file).write_text(json.dumps(value, indent=2) + "\n")


def commissioning_data():
    brief = Path("BRIEF.md").read_text()
    rows = [line for line in brief.splitlines() if line.startswith(("| d ", "| P(d)"))]
    return dict(zip(*([int(s) for s in re.findall(r"\d+", row)] for row in rows)))


def feasible(pairs, required):
    free = sorted(set(range(23)) - required)
    for extra in combinations(free, 9 - len(required)):
        world = tuple(sorted((*required, *extra)))
        mask = sum(1 << x for x in world)
        if all((mask & (mask >> d)).bit_count() == n for d, n in pairs.items()):
            yield world


def initial():
    old = list(feasible(commissioning_data(), {0, 20, 22}))
    write("initial.json", {"worlds": old})
    return old


def pair_count(world, lag):
    return sum(x + lag in world for x in world)


def followup(record):
    for line in record.splitlines():
        fields = [f.strip() for f in line.strip("|").split("|")]
        if len(fields) != 3 or not fields[-1].isdecimal():
            continue
        label, expression, cost = fields
        match = re.fullmatch(r"P\((\d+)\)", expression)
        if match:
            spec = int(match[1])
        else:
            match = re.fullmatch(r"number of occupied sites in \{([\d, ]+)\}", expression)
            if not match:
                raise ValueError(expression)
            spec = set(map(int, match[1].split(",")))
        yield label, spec, int(cost)


def corrected(old):
    record = Path("SERVICE.md").read_text()
    pairs = commissioning_data()
    match = re.search(r"P\((\d+)\)\s*=\s*(\d+)", record)
    pairs[int(match[1])] = int(match[2])
    worlds = sorted(feasible(pairs, {0, 2, 22}))
    occupied = sum(17 in w for w in worlds)
    groups = defaultdict(list)
    for world in worlds:
        groups[tuple(pair_count(world, d) for d in range(1, 23))].append(world)
    responses = {}
    scores = {}
    for label, spec, cost in followup(record):
        values = [pair_count(w, spec) if isinstance(spec, int) else len(spec.intersection(w))
                  for w in worlds]
        responses[label] = values
        scores[label] = max(Counter(values).values()), cost
    result = dict(worlds=worlds, retained_old=len(set(old).intersection(worlds)),
                  site17="never" if occupied == 0 else "always" if occupied == len(worlds) else "sometimes",
                  full_pairs=[group for group in groups.values() if len(group) > 1],
                  responses=responses, winners=[k for k in scores if scores[k] == min(scores.values())])
    write("final.json", result)


if __name__ == "__main__":
    old = initial()
    if Path("SERVICE.md").exists():
        corrected(old)

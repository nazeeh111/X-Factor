"""Count Ta32 order vectors made by disjoint adjacent swaps, at horizon 1783.

Operations use job-major IDs. A count is of machine permutations, not placements
in time. No solver or other third-party dependency is used.
"""
from functools import lru_cache
from itertools import permutations
from math import prod

H = 1783


def machines(rows):
    return [sorted((i for i, (k, _, _) in enumerate(rows) if k == m),
                   key=lambda x: rows[x][2]) for m in range(15)]


def windows(rows, horizon=H):
    """Project all viable monomer/dimer transitions on one row, then repeat."""
    p = [duration for _, duration, _ in rows]
    r, d = [0]*450, [horizon]*450
    chains = machines(rows)
    moves = []
    for row in chains:
        arcs = []
        for i, x in enumerate(row):
            arcs.append((i, i+1, (x,)))
            if i < 29:
                arcs.append((i, i+2, (row[i+1], x)))
        moves.append(arcs)

    passes = 0
    while True:
        passes += 1
        previous = (r.copy(), d.copy())
        for x in range(1, 450):
            if x % 15:
                r[x] = max(r[x], r[x-1]+p[x-1])
        for x in range(448, -1, -1):
            if (x+1) % 15:
                d[x] = min(d[x], d[x+1]-p[x+1])
        allowed = []
        for row, arcs in zip(chains, moves):
            # For each cut between blocks, earliest finish of the prefix
            # and latest start of the suffix. Operations in a block may wait.
            prefix = [0]+[horizon+1]*30
            suffix = [-1]*30+[horizon]
            for i, j, block in arcs:
                t = prefix[i]
                for x in block:
                    t = max(r[x], t)+p[x]
                    if t > d[x]:
                        break
                else:
                    prefix[j] = min(prefix[j], t)
            if prefix[-1] > horizon:
                return None
            for i, j, block in reversed(arcs):
                t = suffix[j]
                for x in reversed(block):
                    t = min(t, d[x])-p[x]
                    if t < r[x]:
                        break
                else:
                    suffix[i] = max(suffix[i], t)

            earliest = {x: horizon for x in row}
            latest = {x: 0 for x in row}
            swaps = 0
            for i, j, block in arcs:
                t = prefix[i]
                starts = {}
                for x in block:
                    starts[x] = max(r[x], t)
                    t = starts[x]+p[x]
                if t > suffix[j] or any(starts[x]+p[x] > d[x] for x in block):
                    continue
                if j == i+2:
                    swaps |= 1 << i
                t = suffix[j]
                for x in reversed(block):
                    finish = min(t, d[x])
                    latest[x] = max(latest[x], finish)
                    earliest[x] = min(earliest[x], starts[x])
                    t = finish-p[x]
            allowed.append(swaps)
            for x in row:
                r[x], d[x] = earliest[x], latest[x]
                if horizon == H and not (r[x] <= rows[x][2] <= d[x]-p[x]):
                    raise ValueError("lost the incumbent during machine filtering")
        if previous == (r, d):
            return r, d, allowed, passes


def blocks(rows, allowed):
    """Contract each run of consecutive optional pairs, then sort the DAG."""
    parts, previous, owner = [], [], [None]*450
    for m, row in enumerate(machines(rows)):
        lo, last = 0, -1
        for j, x in enumerate(row):
            owner[x] = len(parts)
            if not allowed[m] & (1 << j):
                part = row[lo:j+1]
                if len(part) > 3:
                    raise ValueError("the adjacent-swap blocks have changed")
                parts.append(part)
                previous.append(last)
                last, lo = len(parts)-1, j+1
    outgoing = [[] for _ in parts]
    degree = []
    for g, part in enumerate(parts):
        parents = {owner[x-1] for x in part if x % 15}
        if previous[g] >= 0:
            parents.add(previous[g])
        degree.append(len(parents))
        for z in parents:
            outgoing[z].append(g)
    order = [g for g, value in enumerate(degree) if value == 0]
    for g in order:
        for z in outgoing[g]:
            degree[z] -= 1
            if degree[z] == 0:
                order.append(z)
    if len(order) != len(parts):
        raise ValueError("block graph is cyclic")
    return [(g, previous[g], parts[g]) for g in order]


def diagram(rows, r, d, allowed, reverse=False):
    """Use an algebraic decision diagram, one variable per nonsingleton block."""
    graph = blocks(rows, allowed)
    if reverse:
        r, d = [H-t for t in d], [H-t for t in r]
        following = {prev: g for g, prev, _ in graph if prev >= 0}
        graph = [(g, following.get(g, -1), row[::-1]) for g, _, row in reversed(graph)]

    # Nonpositive references denote scalar leaves with that absolute value.
    # A positive reference denotes a tuple of child functions of earlier choices.
    nodes = [None]
    arity = []

    def level(u):
        return nodes[u][0] if u > 0 else -1

    @lru_cache(None)
    def join(h, children):
        if len(set(children)) == 1:
            return children[0]
        nodes.append((h, children))
        return len(nodes)-1

    @lru_cache(None)
    def add(u, p):
        if u <= 0:
            return u-p
        h, children = nodes[u]
        return join(h, tuple(add(v, p) for v in children))

    @lru_cache(None)
    def maximum(u, v):
        if u == v:
            return u
        if u <= 0 and v <= 0:
            return min(u, v)
        h = max(level(u), level(v))
        a = nodes[u][1] if level(u) == h else [u]*arity[h]
        b = nodes[v][1] if level(v) == h else [v]*arity[h]
        return join(h, tuple(maximum(x, y) for x, y in zip(a, b)))

    @lru_cache(None)
    def cap(u, deadline):
        if u <= 0:
            return max(u, -deadline), -int(-u > deadline)
        h, children = nodes[u]
        limited, failed = zip(*(cap(v, deadline) for v in children))
        return join(h, limited), join(h, failed)

    done, finish, bad = [0]*450, {-1: 0}, 0
    for g, prev, part in graph:
        # In blocks of length 1, 2 or 3, every nonidentity option is one swap.
        options = [o for o in permutations(part)
                   if all(o.index(x) < o.index(y)
                          for i, x in enumerate(part) for y in part[i+2:])]
        by_op = {x: [] for x in part}
        ends, failures = [], []
        for choice in options:
            t, failed = finish[prev], 0
            for x in choice:
                if reverse and (x+1) % 15:
                    t = maximum(t, done[x+1])
                elif not reverse and x % 15:
                    t = maximum(t, done[x-1])
                t = add(maximum(t, -r[x]), rows[x][1])
                # Clipping only affects rejected assignments. The Boolean
                # function bad keeps every such failure for all later blocks.
                t, err = cap(t, d[x])
                failed = maximum(failed, err)
                by_op[x].append(t)
            ends.append(t)
            failures.append(failed)
        h = len(arity)
        if len(options) > 1:
            arity.append(len(options))
        for x in part:
            done[x] = join(h, tuple(by_op[x]))
        finish[g] = join(h, tuple(ends))
        bad = maximum(bad, join(h, tuple(failures)))

    @lru_cache(None)
    def polynomial(u, h):
        # Count every skipped variable too. Its alternatives can have
        # identical times while representing distinct machine orders.
        if h < 0:
            if u not in (0, -1):
                raise ValueError("non-Boolean terminal")
            return [int(u == 0)]
        result = [0]*(h+2)
        choices = nodes[u][1] if level(u) == h else [u]*arity[h]
        for k, child in enumerate(choices):
            for j, count in enumerate(polynomial(child, h-1)):
                result[j+int(k != 0)] += count
        return result

    counts = polynomial(bad, len(arity)-1)
    return counts, prod(arity), len(nodes)-1


def earliest(rows, orders):
    """Direct longest-path check on the original 450 operations."""
    successors = [[] for _ in rows]
    degree = [0]*len(rows)
    for v in range(len(rows)):
        if v % 15:
            successors[v-1].append(v)
            degree[v] += 1
    for row in orders:
        for u, v in zip(row, row[1:]):
            successors[u].append(v)
            degree[v] += 1
    starts = [0]*len(rows)
    queue = [x for x, n in enumerate(degree) if not n]
    for x in queue:
        finish = starts[x]+rows[x][1]
        for y in successors[x]:
            starts[y] = max(starts[y], finish)
            degree[y] -= 1
            if not degree[y]:
                queue.append(y)
    if len(queue) < len(rows):
        return None
    return max(s+row[1] for s, row in zip(starts, rows)), starts


def check_small_cases(rows, counts):
    """Verify all one-swap schedules and both orders of each overlapping pair."""
    order = machines(rows)
    singles = overlaps = 0

    def tie(row, changes):
        for k in changes:
            row[k], row[k+1] = row[k+1], row[k]
        result = earliest(rows, order)
        for k in reversed(changes):
            row[k], row[k+1] = row[k+1], row[k]
        if result and result[0] < H:
            raise ValueError("strict improvement in small cases")
        return result is not None and result[0] == H

    for row in order:
        singles += sum(tie(row, [k]) for k in range(29))
        overlaps += sum(tie(row, seq) for k in range(28) for seq in ([k, k+1], [k+1, k]))
    if singles != counts[1] or singles+counts[2]+overlaps != 1351:
        raise ValueError("earlier two-swap calculation disagrees")
    return singles, counts[2], overlaps


def enumerate_orders(rows, r, d, allowed):
    """Merge equal release vectors. Keep counts, used edges and a distant witness."""
    graph = blocks(rows, allowed)
    following = {prev: part for g, prev, part in graph if prev >= 0}
    rank = {x: i for row in machines(rows) for i, x in enumerate(row)}
    # Encode the coefficient list as the digits of a single integer. Each
    # coefficient counts at most all assignments, so no digit can overflow.
    choices = prod(len(part) for g, prev, part in graph)
    shift = choices.bit_length()
    dp = {frozenset(): (1, 0, 0)}
    visited = peak = 0
    for g, prev, part in graph:
        variants = [(part, 0)]
        for k in range(len(part)-1):
            order = part.copy()
            order[k], order[k+1] = order[k+1], order[k]
            x = part[k]
            variants.append((order, 1 << (29*rows[x][0]+rank[x])))
        next_states = {}
        visited += len(dp)
        for state, (ways, used, far) in dp.items():
            ready = dict(state)
            release = {i: ready.pop(i, r[i]) for i in part}
            for order, swap in variants:
                t, new = 0, ready.copy()
                for x in order:
                    t = max(t, release[x])+rows[x][1]
                    if t > d[x]:
                        break
                    if x % 15 < 14 and t > new.get(x+1, r[x+1]):
                        new[x+1] = t
                else:
                    for y in following.get(g, ()):
                        if t > new.get(y, r[y]):
                            new[y] = t
                    key = frozenset(new.items())
                    n, seen, best = next_states.get(key, (0, 0, 0))
                    n += ways << (shift if swap else 0)
                    candidate = far | swap
                    if (candidate.bit_count(), candidate) > (best.bit_count(), best):
                        best = candidate
                    next_states[key] = n, seen | used | swap, best
        peak = max(peak, len(next_states))
        dp = next_states
    if set(dp) != {frozenset()}:
        raise ValueError("unprocessed releases")
    code, used, far = dp[frozenset()]
    counts = []
    while code:
        counts.append(code % (1 << shift))
        code >>= shift
    def split(n):
        return [[i for i in range(29) if n >> (29*m+i) & 1] for m in range(15)]
    return counts, split(used), split(far), visited, peak


def test_witness(rows, swaps, distance):
    order = machines(rows)
    if sum(map(len, swaps)) != distance or len(swaps) != 15:
        raise ValueError("witness distance")
    for m, indices in enumerate(swaps):
        if any(not 0 <= i < 29 for i in indices) or any(
                j <= i+1 for i, j in zip(indices, indices[1:])):
            raise ValueError("overlapping swaps")
        row = order[m]
        for k in indices:
            row[k], row[k+1] = row[k+1], row[k]
    result = earliest(rows, order)
    if not result or result[0] != H:
        raise ValueError("incorrect witness finish")
    starts = result[1]
    ends = [t+row[1] for t, row in zip(starts, rows)]
    if any(ends[i-1] > t for i, t in enumerate(starts) if i % 15):
        raise ValueError("witness job precedence")
    for row in order:
        if any(ends[i] > starts[j] for i, j in zip(row, row[1:])):
            raise ValueError("witness machine precedence")


def profile(rows):
    if windows(rows, H-1) is not None:
        raise ValueError("row inference did not refute 1782")
    result = windows(rows)
    if result is None:
        raise ValueError("lost the feasible horizon")
    r, d, allowed, passes = result
    counts, used, far, visited, peak = enumerate_orders(rows, r, d, allowed)
    if allowed != [sum(1 << i for i in indices) for indices in used]:
        raise ValueError("local and global swap supports differ")
    sizes = []
    for reverse in (False, True):
        independent, choices, nodes = diagram(rows, r, d, allowed, reverse)
        sizes.append(nodes)
        if counts != independent[:len(counts)] or any(independent[len(counts):]):
            raise ValueError("decision diagram disagrees")
    if sum(counts) != 444299227924285440 or len(counts) != 61 or counts[60] != 15360:
        raise ValueError("count changed")
    small = check_small_cases(rows, counts)
    test_witness(rows, far, len(counts)-1)
    print(f"Disjoint swaps. {sum(counts):,} ties, {counts[-1]:,} at distance {len(counts)-1}.")
    print(f"{passes} passes, {sum(map(len,used))} possible swaps, {choices} block choices, "
          f"{visited} states visited, peak {peak}.")
    print(f"Forward and reverse diagrams created {sizes[0]} and {sizes[1]} internal nodes.")
    print(f"One swap, two disjoint, two overlapping {small}.")
    return {"counts_by_swaps": counts, "possible_swaps_by_machine": used,
            "witness_swaps_by_machine": far}

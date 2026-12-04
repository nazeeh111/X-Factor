"""Independent exact feasibility check for a bounded-span ruler containing a fixed core."""
from itertools import combinations


def distances(marks):
    return [b - a for a, b in combinations(sorted(marks), 2)]


def ruler(marks):
    if not isinstance(marks, (list, tuple)) or not marks or any(type(x) is not int for x in marks):
        return False
    differences = distances(marks)
    return all(differences) and len(set(differences)) == len(differences)


def contains(marks, anchor):
    return any(all(shift + sign * (a - anchor[0]) in marks for a in anchor)
               for shift in marks for sign in (1, -1))


def decision(core, order, bound):
    """Return one completion or None after exhaustion. Core is in fixed absolute coordinates."""
    core = tuple(sorted(core))
    if not ruler(core) or len(core) > order or core[-1] - core[0] > bound:
        return None
    if len(core) == order:
        return list(core)
    used = frozenset(distances(core))
    points = []
    cross = []
    for x in range(core[-1] - bound, core[0] + bound + 1):
        dx = frozenset(abs(x - a) for a in core)
        if x not in core and len(dx) == len(core) and dx.isdisjoint(used):
            points.append(x)
            cross.append(dx)
    # Every feasible completion is a clique, though a clique need not be a ruler.
    compatible = [0] * len(points)
    for j, x in enumerate(points):
        for i, y in enumerate(points[:j]):
            delta = x - y
            if (delta <= bound and delta not in used and delta not in cross[i]
                    and delta not in cross[j] and cross[i].isdisjoint(cross[j])):
                compatible[j] |= 1 << i
                compatible[i] |= 1 << j

    def color(bits):
        order_ = []
        caps = []
        count = 0
        while bits:
            count += 1
            free = bits
            while free:
                b = free & -free
                k = b.bit_length() - 1
                order_.append(k)
                caps.append(count)
                bits ^= b
                free &= bits & ~compatible[k]
        return order_, caps

    def explore(bits, taken, ds):
        needed = order - len(core) - len(taken)
        if needed == 0:
            answer = sorted((*core, *taken))
            assert ruler(answer) and answer[-1] - answer[0] <= bound
            return answer
        ordered, caps = color(bits)
        for i, cap in reversed(list(zip(ordered, caps))):
            if cap < needed:
                return None
            bits ^= 1 << i
            x = points[i]
            extra = cross[i].union(abs(x - t) for t in taken)
            if len(extra) == len(core) + len(taken) and extra.isdisjoint(ds):
                result = explore(bits & compatible[i], taken + (x,), ds | extra)
                if result is not None:
                    return result
        return None

    return explore((1 << len(points)) - 1, (), used)

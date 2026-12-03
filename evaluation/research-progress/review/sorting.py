"""Check all binary inputs simultaneously, using one Python integer per wire."""


def failures(candidate):
    if not isinstance(candidate, dict) or type(candidate.get("width")) is not int or candidate["width"] != 14:
        raise ValueError("Expected a width-14 network")
    gates = candidate["comparators"]
    if not isinstance(gates, list):
        raise ValueError("Comparators must form an ordered list")
    width = 14
    cases = 1 << width
    all_bits = (1 << cases) - 1
    wires = []
    for wire in range(width):
        span = 1 << wire
        # Repeat span zero bits followed by span one bits.
        wires.append(((1 << span) - 1) * (all_bits // ((1 << (2 * span)) - 1)) << span)
    for pair in gates:
        if not isinstance(pair, list) or len(pair) != 2 or any(type(x) is not int for x in pair):
            raise ValueError("Invalid comparator")
        a, b = pair
        if not 0 <= a < b < width:
            raise ValueError("Invalid wire indices")
        wires[a], wires[b] = wires[a] & wires[b], wires[a] | wires[b]
    unsorted = 0
    for left, right in zip(wires, wires[1:]):
        unsorted |= left & ~right
    return unsorted.bit_count()

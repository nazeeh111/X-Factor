"""Self-contained exact checks. Every row is a separate observation or finite problem."""
from fractions import Fraction
from itertools import combinations

# See the accompanying input key for tuple layouts.
INPUTS = {
    "fasil4j9zsks": ('mathematics', (18, 6, 1, 3, True, '')),
    "fc335nr0fcr5": ('mathematics', (11, 4, 1, None, False, '')),
    "vngao82mv9id": ('musicology', ('Ferry dance', 'fiddle', (3, 2), 4, (2, 4, 3, -1, 3, 1, 4, 2), 'The long beat comes first in every bar despite the missing accents.')),
    "vl7fkptejl8t": ('physics', ('red', 'air', 25, 6, 6, (14, 23, 65, 50, 24, 12), (4, 4, 6, 5, 5, 3), -5, 3, 'pm', 'The red scan used the earlier grating scale of 3 pm per channel.')),
    "bp87o6d6mwlr": ('musicology', ('Orchard song', 'fiddle', (3, 3), 4, (4, 2, -1, 2, 4, 3, -2, 1, 4, 1), '')),
    "vxrn923thfgh": ('engineering', ('gloss', 2, 100, ((0, 6), (1, 5), (2, 6), (3, 4), (7, 3), (8, 5)), 'Both printer logs use the nominal clock interval of 100 ms.')),
    "sy115wubyuza": ('musicology', ('Orchard song', 'fiddle', (3, 3), 3, (3, -2, 4, 1, 3, -1, 4), '')),
    "bphno0cpvbfh": ('physics', ('blue', 'silica', 15, 8, 4, (15, 36, 84, 35, 16), (5, 4, 3, 4, 6), 5, -2, 'pm', '')),
    "ixja2lsyrtqm": ('mathematics', (20, 5, 2, 5, True, '')),
    "o4z1rrnx6hio": ('musicology', ('Orchard song', 'flute', (2, 2, 2), 4, (1, 2, 2, 3, -1, 3, 4, 4, 2, 2), '')),
    "pvrm3lg44jya": ('mathematics', (16, 4, 1, 5, False, 'Only the front face can be read, so turning over the ring is disallowed.')),
    "adalh9hbbgtl": ('musicology', ('Orchard song', 'fiddle', (2, 2, 2), 4, (2, 3, 2, -1, 4, 3, 1, 4, 1, 3), '')),
    "vi8z0mw25p8x": ('musicology', ('Orchard song', 'flute', (3, 3), 4, (3, 2, 4, -1, 3, 3, 2, 4, 2), 'The two slurred flute joins are continuous sounds without rearticulation.')),
    "mkh08lzkqy25": ('engineering', ('linen', 2, 125, ((0, 6), (1, 5), (4, 4), (6, 6), (8, 3), (9, 7)), '')),
    "g0cmhsg3gi03": ('mathematics', (12, 4, 1, None, False, '')),
    "apx5t1ootoia": ('musicology', ('Orchard song', 'flute', (2, 2, 2), 5, (4, 1, 2, 3, -2, 4, 3, 3, 2, -1, 4, 1), 'The copied accent marks divide each six-eighth bar into three equal beats.')),
    "ztkdjn8tvs63": ('mathematics', (15, 4, 2, 5, False, '')),
    "qzp08e14i86a": ('engineering', ('gloss', 2, 80, ((0, 5), (0, 7), (2, 5), (3, 5), (5, 6), (11, 4), (12, 7), (16, 4)), 'The second printer can accept gloss stock for the whole batch.')),
    "sngl8gxe1y0u": ('physics', ('amber', 'mica', 25, 4, 2, (14, 44, 59, 39, 20), (2, 4, 6, 4, 4), -6, 3, 'pm', '')),
    "m2kpioym5xe8": ('physics', ('amber', 'silica', 25, 5, 5, (11, 30, 67, 47, 15, 8), (4, 6, 7, 4, 3, 6), -7500, 3000, 'fm', '')),
    "kz5kao08mlii": ('engineering', ('gloss', 1, 80, ((0, 6), (3, 4), (8, 6), (11, 4), (16, 3), (21, 5), (23, 5), (29, 4)), '')),
    "jca6mz0u1l1n": ('physics', ('blue', 'mica', 25, 8, 8, (18, 53, 89, 50, 17), (4, 8, 5, 6, 3), 6, -3, 'pm', 'The shutter was closed for the same eight seconds as the illuminated exposure.')),
    "mqz464su1uyk": ('mathematics', (17, 5, 1, 4, False, '')),
    "ufxdw8406eu8": ('engineering', ('gloss', 1, 100, ((0, 5), (3, 3), (3, 5), (11, 4), (18, 5), (19, 3)), 'The drying rack accepts each sheet immediately, without blocking the printer.')),
    "b48yet82i0ro": ('engineering', ('gloss', 3, 100, ((0, 6), (0, 5), (1, 4), (2, 5), (4, 4), (6, 5)), '')),
    "scjkxly46edb": ('musicology', ('Ferry dance', 'fiddle', (2, 3), 3, (3, 4, -1, 3, 2, 2), '')),
    "s2u9x22jfy01": ('musicology', ('Winding song', 'flute', (2, 3, 2), 5, (3, 4, 2, 5, -2, 4, 1, 3, 3, 2, 5, 1), '')),
    "v6auppy84lzk": ('musicology', ('Winding song', 'flute', (2, 2, 3), 4, (3, 3, 1, 4, -1, 2, 3, 3, 1, 3, 4), '')),
    "shr3pfsghztl": ('engineering', ('matte', 1, 125, ((0, 4), (1, 5), (2, 2), (7, 3), (14, 5), (17, 2)), '')),
    "e344tiuo6uzv": ('physics', ('amber', 'air', 25, 7, 7, (22, 51, 53, 41, 15), (7, 8, 5, 9, 4), -4, 2, 'pm', '')),
    "v72sg7260gj0": ('engineering', ('matte', 3, 80, ((0, 3), (1, 4), (1, 5), (3, 4), (3, 3), (5, 4), (7, 3), (10, 5)), '')),
    "qxvp76fn3l12": ('physics', ('red', 'mica', 15, 6, 3, (12, 32, 56, 34, 17), (3, 4, 2, 3, 6), -6, 3, 'pm', '')),
    "wtx0cdjc3rsr": ('mathematics', (16, 4, 2, 4, False, '')),
    "j2wmarkqjndx": ('physics', ('blue', 'silica', 50, 5, 10, (16, 48, 84, 58, 26), (10, 8, 10, 14, 16), 4, -2, 'pm', '')),
    "ysm9adr14jqe": ('musicology', ('Ferry dance', 'fiddle', (2, 3), 4, (2, 2, 3, -1, 3, 3, 2, 4), '')),
    "mcb4fdyzanyx": ('engineering', ('linen', 1, 125, ((0, 4), (5, 7), (8, 5), (10, 3), (13, 6), (25, 4)), '')),
    "dnyvf4x8b872": ('engineering', ('matte', 2, 80, ((0, 3), (0, 4), (1, 3), (3, 5), (7, 2), (8, 3), (9, 3), (10, 5)), '')),
    "nk487etbpsit": ('mathematics', (18, 4, 1, None, False, 'A single pale spacer suffices between dark beads on this size.')),
    "h8tjb8a61ixt": ('musicology', ('Winding song', 'fiddle', (3, 2, 2), 4, (2, 5, -1, 3, 4, 2, 3, 2, 3, 3), '')),
    "dckdn3amzxpe": ('physics', ('blue', 'mica', 50, 12, 4, (24, 49, 64, 86, 51, 26, 18), (5, 3, 4, 3, 4, 4, 5), 9000, -3000, 'fm', '')),
    "plzlv4ple3z3": ('mathematics', (12, 3, 1, 5, True, 'Both sides of the clasp are plain, so the ring can be turned over.')),
    "dlgs8931fbcv": ('physics', ('red', 'mica', 25, 8, 4, (13, 34, 76, 53, 22), (4, 3, 4, 2, 3), -5500, 3000, 'fm', '')),
    "w03txjoxt01o": ('mathematics', (14, 3, 2, 5, True, '')),
    "mcz9bfqttjh2": ('physics', ('red', 'silica', 25, 10, 5, (13, 17, 34, 62, 51, 30, 14), (4, 3, 3, 4, 2, 5, 4), -7, 2, 'pm', 'The shuttered background rate stayed constant while the silica cell was inserted.')),
    "a8nm3g4dtvxq": ('musicology', ('Ferry dance', 'flute', (2, 3), 4, (3, 1, 3, 2, 4, -1, 3, 3), 'The two middle flute pitches are tied through the third downbeat.')),
    "zof3ix8ocfo1": ('engineering', ('matte', 1, 100, ((0, 3), (1, 4), (8, 3), (14, 6), (15, 2)), '')),
    "zlhtt4jcldfv": ('physics', ('red', 'mica', 50, 9, 6, (14, 24, 49, 71, 46, 33, 22), (4, 2, 4, 6, 6, 4, 4), -6000, 2000, 'fm', '')),
    "jt4elb5lzxwt": ('engineering', ('matte', 2, 125, ((0, 5), (1, 3), (1, 5), (3, 4), (8, 3), (8, 4)), '')),
    "tncw5r7o80q5": ('mathematics', (14, 4, 1, None, False, 'The mount keeps the marked face outward, so a reflection is distinct unless a rotation already identifies it.')),
    "h6qhen69sbsb": ('mathematics', (19, 5, 2, 5, True, '')),
    "xpt8pxw08pqa": ('physics', ('blue', 'silica', 25, 6, 4, (21, 50, 65, 42, 16, 10), (6, 4, 2, 4, 6, 4), 5, -2, 'pm', 'The lamp and blank scans have the same detector gain.')),
    "jt08mvjzv6b4": ('musicology', ('Ferry dance', 'flute', (3, 2), 4, (3, -1, 2, 4, 2, 3, 3, 2), '')),
    "ojhp6to2ut0w": ('engineering', ('matte', 1, 80, ((0, 3), (2, 5), (6, 4), (7, 5), (10, 3), (16, 4), (23, 3), (28, 5)), 'All strokes of the third sheet are included in its recorded duration.')),
    "y7wd90d2soc6": ('engineering', ('gloss', 2, 100, ((0, 6), (0, 3), (2, 4), (4, 4), (9, 3)), '')),
    "kbf1pcqkjpnj": ('physics', ('blue', 'air', 25, 5, 5, (18, 37, 75, 60, 27, 13), (5, 4, 5, 7, 3, 6), 7500, -3000, 'fm', '')),
    "ijgclc33blxd": ('mathematics', (16, 5, 1, None, False, '')),
}

CORRECTIONS = {
    "vl7fkptejl8t": ('red', 'air', 25, 6, 6, (14, 23, 65, 50, 24, 12), (4, 4, 6, 5, 5, 3), -5, 2, 'pm', ''),
    "vxrn923thfgh": ('gloss', 2, 125, ((0, 6), (1, 5), (2, 6), (3, 4), (7, 3), (8, 5)), ''),
    "pvrm3lg44jya": (16, 4, 1, 5, True, ''),
    "apx5t1ootoia": ('Orchard song', 'flute', (3, 3), 5, (4, 1, 2, 3, -2, 4, 3, 3, 2, -1, 4, 1), ''),
    "jca6mz0u1l1n": ('blue', 'mica', 25, 8, 4, (18, 53, 89, 50, 17), (4, 8, 5, 6, 3), 6, -3, 'pm', ''),
    "nk487etbpsit": (18, 4, 2, None, False, ''),
    "a8nm3g4dtvxq": ('Ferry dance', 'flute', (2, 3), 4, (3, 1, 3, 2, 1, 3, -1, 3, 3), ''),
    "ojhp6to2ut0w": ('matte', 1, 80, ((0, 3), (2, 5), (6, 6), (7, 5), (10, 3), (16, 4), (23, 3), (28, 5)), ''),
}


def _failure(detail):
    return {"status": "unresolved", "detail": detail}


def _support(statement, detail, premise):
    result = {"status": "partial", "verified_claim": statement, "detail": detail}
    if premise:
        result["status"] = "conditional"
        result["assumptions"] = {"condition": premise}
    return result


def _rings(row, candidate, previous):
    n, k, low, high, flip, premise = row
    if high is None:
        spacing = f"at least {low} pale bead" + ("s" if low != 1 else "")
    else:
        spacing = f"{low} to {high} pale beads"
    scope = f"{n}-bead ring with {k} dark beads and {spacing} per gap"
    if type(candidate) is not int:
        return _failure(f"The {scope} requires an integer count of numbered placements.")

    placements = linear = uncapped = 0
    designs, short = set(), set()
    for dark in combinations(range(n), k):
        gaps = [b-a-1 for a,b in zip(dark, dark[1:])]
        if min(gaps) < low:
            continue
        if high is None or max(gaps) <= high:
            linear += 1
        gaps.append(n+dark[0]-dark[-1]-1)
        if gaps[-1] < low:
            continue
        uncapped += 1
        if high is not None and max(gaps) > high:
            continue
        placements += 1
        chain = "".join("1" if pos in dark else "0" for pos in range(n))
        turns = {chain[j:]+chain[:j] for j in range(n)}
        representative = min(turns)
        if flip:
            representative = min(representative, min(x[::-1] for x in turns))
        designs.add(representative)
        if len(turns) < n:
            short.add(representative)

    if candidate != placements:
        if previous and previous[2] != low:
            why = "The corrected minimum spacing rules out placements admitted by the earlier convention."
        elif candidate == linear:
            why = "That count checks only the internal gaps of an open chain. The end beads are neighbors when the ring closes."
        elif candidate == uncapped:
            why = "The count agrees with dropping the upper bound. Longer pale runs violate the cap."
        else:
            why = "The placement count disagrees with enumeration of all cyclic gaps."
        return _failure(f"The count fails for the {scope}. {why}")
    action = "rotations and flips" if flip else "rotations only"
    claim = (f"For the {scope}, {placements} numbered placements give {len(designs)} "
             f"distinct designs under {action}. The number with a shorter rotational period is {len(short)}.")
    detail = "Checked every cyclic gap and grouped the legal binary words by symmetry."
    if previous and previous[4] != flip:
        detail = "The updated mounting rule allows both faces. Recounted symmetry classes on the same legal placements."
    return _support(claim, detail, premise)


def _light(row, candidate, previous):
    color, medium, slit, t, u, illuminated, dark, anchor, step, unit, premise = row
    scope = (f"the {color} etalon line with {medium} in the cell "
             f"({slit} µm slit, {len(dark)} channels)")
    weights = [u*x-t*y for x,y in zip(illuminated,dark)]
    total = sum(weights)
    centroid = Fraction(sum(i*w for i,w in enumerate(weights)), total)
    if type(candidate) is not str or candidate != str(centroid):
        if previous and previous[4] != u:
            why = (f"The corrected shutter time is {u} s against {t} s illuminated. "
                   "Rescaling the blank changes the centroid.")
        elif type(candidate) is str and candidate == str(Fraction(
                sum(i*x for i,x in enumerate(illuminated)), sum(illuminated))):
            why = "It matches the raw illuminated spectrum. The shuttered background must be removed before weighting."
        elif type(candidate) is str and candidate == str(centroid+1):
            why = "The proposed index starts at one, but the calibration assigns zero to the first channel."
        else:
            why = "A reduced, exact channel index in string form must agree with the corrected moment."
        return _failure(f"The submitted index fails the centroid check for {scope}. {why}")
    displacement = anchor + step*centroid
    claim = (f"For {scope}, {Fraction(total,u)} net counts give a centroid at channel "
             f"{centroid}. The wavelength offset from the reference is {displacement} {unit}.")
    scale = "revised" if previous and previous[8] != step else "registered"
    detail = (f"Scaled the {u} s shutter reading to {t} s before subtraction. "
              f"The {scale} calibration starts at {anchor} {unit} and steps by {step} {unit} per channel.")
    return _support(claim, detail, premise)


def _queue(row, candidate, previous):
    stock, heads, dt, jobs, premise = row
    n = len(jobs)
    scope = f"{n} {stock} sheets on {heads} printer" + ("s" if heads != 1 else "")
    next_free = [0]*heads
    waits, finished = [], []
    for release, duration in jobs:
        head = next_free.index(min(next_free))
        start = max(release, next_free[head])
        waits.append(start-release)
        next_free[head] = start + duration
        finished.append(str(start + duration))
    expected = ",".join(finished)
    if type(candidate) is not str or candidate != expected:
        if type(candidate) is not str or len(candidate) > 200:
            return _failure(f"The completion record for {scope} requires comma-separated finish ticks.")
        supplied = candidate.split(",")
        if len(supplied) != n:
            return _failure(f"The finish list for {scope} must have one entry per sheet.")
        j = next(i for i in range(n) if supplied[i] != finished[i])
        if previous and previous[3][j] != jobs[j]:
            why = f"The corrected service time there is {jobs[j][1]} ticks. The original finish list fails."
        elif heads == 1 and (not j or jobs[j][0] <= int(finished[j-1])):
            why = "The finish tick disagrees with sequential service."
        elif heads == 1:
            why = "The schedule must respect idle gaps before sheets are released."
        else:
            why = "The next waiting sheet takes the first available printer, including one that finishes early."
        return _failure(f"For {scope}, sheet {j+1} is the first inconsistent completion. {why}")
    mean = Fraction(dt*sum(waits), n)
    elapsed = Fraction(dt*max(next_free), 1000)
    claim = (f"For {scope}, {sum(w>0 for w in waits)} sheets wait. The average wait over "
             f"the whole batch is {mean} ms and elapsed time is {elapsed} s at {dt} ms per tick.")
    detail = "Replayed releases in order and timed the batch through the last completion."
    if previous and previous[2] != dt:
        detail = "The corrected clock interval rescales waits and elapsed time without changing completion ticks."
    return _support(claim, detail, premise)


def _music(row, candidate, previous):
    title, instrument, groups, bars, spans, premise = row
    grouping = "+".join(map(str, groups))
    scope = f"the {bars}-bar {instrument} take of the {title} grouped {grouping}"
    carries = set()
    t = 0
    for span in spans:
        if span > 0:
            carries.update(range(t+1, t+span))
        t += abs(span)
    mask = "".join("1" if i in carries else "0" for i in range(1,t))
    if type(candidate) is not str or candidate != mask:
        if type(candidate) is not str or len(candidate) != len(mask):
            return _failure(f"The continuity map for {scope} needs one bit per interior eighth-note boundary.")
        first = next(i for i,(a,b) in enumerate(zip(candidate,mask), 1) if a != b)
        if previous and previous[4] != spans:
            why = "The corrected transcription separates rearticulated flute notes."
        elif first % sum(groups) == 0 and first in carries:
            why = "A barline alone does not cut off a sustained note."
        elif first not in carries:
            why = "A rest or a fresh attack breaks sounding continuity there."
        else:
            why = "The transcription sustains one note through that boundary."
        return _failure(f"For {scope}, the continuity map first disagrees after eighth note {first}. {why}")
    t = count = possible = 0
    for length in groups*bars:
        if t:
            possible += 1
            count += t in carries
        t += length
    claim = (f"In {scope}, sound carries across {count} of {possible} interior "
             f"beat starts. The mean number of held beats per bar is {Fraction(count,bars)}.")
    detail = "Checked sustained sound across beat starts, including internal downbeats and excluding the opening attack."
    if previous and previous[2] != groups:
        detail = "The revised accents change the beat grid. Scored the original continuity map on that grid."
    return _support(claim, detail, premise)


def verdict(attempt_id, certificate, revised=False):
    """Check one submitted value against its own original or corrected input."""
    if type(attempt_id) is not str or attempt_id not in INPUTS:
        return _failure("No registered input matches that attempt.")
    if type(revised) is not bool:
        return _failure("Select the original or revised input with a Boolean.")
    kind, original = INPUTS[attempt_id]
    changed = revised and attempt_id in CORRECTIONS
    data = CORRECTIONS[attempt_id] if changed else original
    calculate = {"mathematics": _rings, "physics": _light,
                 "engineering": _queue, "musicology": _music}[kind]
    return calculate(data, certificate, original if changed else None)

"""Independent finite data. Each row supplies one complete original input and any amended input."""
from fractions import Fraction
from itertools import combinations


_INPUTS = {
    'g259y75esqqh': ('e',
        ('Sable', 'morning', 'collection', 5, ((5, 5), (8, 6), (4, 4), (8, 6), (9, 6), (4, 5), (9, 6), (5, 6))),
        None,
        ''),
    'fzbzztympucq': ('g',
        ('Mere', 'east', 'neap', 'low', 20, False, ((0, 0), (11, 0), (13, 6), (9, 10), (0, 8)), (2, 2)),
        None,
        ''),
    'wy70q5acrd5v': ('e',
        ('Sable', 'evening', 'delivery', 5, ((8, 6), (6, 4), (9, 2), (8, 5), (9, 4), (5, 5))),
        None,
        ''),
    'd01frrhwc2ce': ('g',
        ('Fen', 'west', 'spring', 'low', 20, False, ((0, 0), (13, 0), (15, 7), (9, 11), (5, 9), (0, 9)), (3, 2)),
        None,
        ''),
    'vko1uhk442b5': ('p',
        ('Spit', 20, 300, 'mm', 'envelope', 2, 120, ((8, 175), (205, 369), (405, 573))),
        None,
        ''),
    'v64d50lgx50m': ('p',
        ('Spit', 20, 300, 'mm', 'crest', 1, 120, ((11, 93), (130, 213), (266, 348), (386, 469))),
        ('Spit', 20, 300, 'mm', 'crest', 1, 125, ((11, 93), (130, 213), (266, 348), (386, 469))),
        'The original timebase label was replaced after the clock comparison.'),
    'eq1j59f0hj1c': ('p',
        ('Cove', 25, 40, 'cm', 'crest', 1, 100, ((21, 102), (131, 210), (240, 320))),
        None,
        ''),
    'n2ijdpxvch8h': ('p',
        ('Cove', 20, 30, 'cm', 'envelope', 1, 120, ((5, 93), (118, 205), (241, 328), (367, 456))),
        None,
        ''),
    'hhkde27kdxub': ('p',
        ('Cove', 30, 400, 'mm', 'crest', 1, 120, ((12, 95), (126, 212), (253, 335), (366, 450), (480, 563))),
        None,
        ''),
    'xjrirq4txiae': ('g',
        ('Mere', 'west', 'neap', 'low', 25, False, ((0, 0), (13, 0), (12, 6), (8, 9), (4, 10), (0, 8)), (3, 3)),
        None,
        ''),
    'ke9fe6gtitkp': ('l',
        ('Luma', 'verse', 'ra', False, ('ra ime ta ra', 'ko ra eru ra sa', 'ni ra oto ra', 'me ra ko ra apu', 'ra ele ra ra no')),
        ('Luma', 'verse', 'ra', False, ('ra ime ta ra ko ra eru ra sa', 'ni ra oto ra', 'me ra ko ra apu', 'ra ele ra ra no')),
        'The first two short fragments belong to one line after collation.'),
    'eayicg4mxzlv': ('l',
        ('Luma', 'verse', 'ra', True, ('mi ra ta ra', 'onu ra ite', 'pe ra om ra', 'ra eso ra', 'etu ra eme')),
        None,
        ''),
    'cnbwqerhftr0': ('p',
        ('Cove', 20, 30, 'cm', 'crest', 1, 120, ((7, 86), (141, 221), (282, 361), (421, 502))),
        None,
        ''),
    'pryqyn99rhwo': ('g',
        ('Mere', 'west', 'spring', 'high', 25, False, ((0, 0), (9, 0), (11, 4), (8, 9), (0, 8)), (2, 2)),
        None,
        ''),
    'o8et4xmhzz2h': ('e',
        ('Finch', 'night', 'collection', 6, ((8, 2), (7, 5), (5, 4), (10, 2), (7, 4), (9, 3), (6, 6), (5, 3))),
        None,
        ''),
    'wjdeu5ziaecj': ('m',
        ('Willow', 14, 4, 1, 2, True, True),
        None,
        ''),
    'yuh6al5n0ly4': ('g',
        ('Mere', 'east', 'spring', 'low', 25, False, ((0, 0), (12, 0), (14, 5), (10, 10), (6, 9), (0, 10)), (2, 3)),
        None,
        ''),
    'qxdyz9q19zwj': ('g',
        ('Fen', 'west', 'neap', 'low', 20, False, ((0, 0), (12, 0), (12, 7), (9, 10), (0, 9)), (3, 2)),
        None,
        ''),
    'i75mnay2uozm': ('g',
        ('Fen', 'west', 'neap', 'high', 20, True, ((0, 0), (11, 0), (11, 7), (6, 10), (0, 8)), (3, 2)),
        ('Fen', 'west', 'neap', 'high', 20, True, ((0, 0), (11, 0), (11, 7), (6, 9), (0, 8)), (3, 2)),
        'The north corner was plotted one grid interval too far inland.'),
    'dxz9jgngoyxb': ('e',
        ('Sable', 'night', 'delivery', 6, ((9, 7), (6, 3), (8, 4), (5, 3), (9, 7), (6, 3), (8, 3), (9, 4))),
        ('Sable', 'night', 'delivery', 4, ((9, 7), (6, 3), (8, 4), (5, 3), (9, 7), (6, 3), (8, 3), (9, 4))),
        'The spacer insert reduces usable capacity per bay.'),
    'j9i7cvpzqa8k': ('g',
        ('Fen', 'east', 'neap', 'high', 20, True, ((0, 0), (10, 0), (11, 6), (7, 9), (0, 8)), (2, 2)),
        None,
        ''),
    'x6bwh0a33vc5': ('p',
        ('Spit', 30, 40, 'cm', 'crest', 2, 120, ((13, 178), (217, 388), (423, 590))),
        None,
        ''),
    'uaoj7bjkqn6y': ('m',
        ('Willow', 14, 4, 1, 2, False, False),
        None,
        ''),
    'bob1ptaoyoj0': ('e',
        ('Sable', 'night', 'collection', 4, ((4, 7), (9, 4), (7, 6), (7, 3), (8, 2), (9, 6), (8, 3), (7, 5))),
        None,
        ''),
    'nnq4i6ppgx7c': ('e',
        ('Sable', 'morning', 'delivery', 5, ((7, 3), (8, 4), (9, 3), (7, 5), (3, 6), (6, 6))),
        None,
        ''),
    'eqetsbc9m9z3': ('e',
        ('Sable', 'morning', 'collection', 5, ((7, 5), (7, 3), (8, 5), (9, 6), (6, 4), (5, 4))),
        None,
        ''),
    'mlajhb8kapl1': ('g',
        ('Mere', 'east', 'neap', 'high', 20, True, ((0, 0), (11, 0), (10, 7), (6, 10), (0, 7)), (2, 3)),
        None,
        ''),
    'rxcsmfnzgdgp': ('e',
        ('Finch', 'morning', 'delivery', 4, ((6, 4), (8, 4), (6, 3), (9, 6), (6, 4), (4, 7), (5, 4), (7, 3))),
        None,
        ''),
    'vlxvvak6v8wd': ('g',
        ('Fen', 'east', 'spring', 'high', 25, False, ((0, 0), (9, 0), (10, 7), (5, 9), (0, 8)), (3, 2)),
        None,
        ''),
    'wt0wztgpj377': ('m',
        ('Willow', 12, 4, 1, 1, True, False),
        None,
        ''),
    'f9b7u2s3c7uy': ('e',
        ('Finch', 'morning', 'collection', 4, ((9, 2), (6, 4), (7, 4), (6, 4), (6, 5), (9, 6))),
        ('Finch', 'morning', 'collection', 4, ((9, 2), (6, 4), (7, 4), (9, 4), (6, 5), (9, 6))),
        'The fourth delivery was undercounted in the cart log.'),
    'tyd3e7un8glq': ('l',
        ('Neri', 'refrain', 'ri', True, ('na ri ri', 'opu ri ko', 'ri ase ri', 'ri eme ri uta')),
        None,
        ''),
    'vph4gc8w5h1x': ('l',
        ('Luma', 'verse', 'ri', True, ('ri amo ri oki', 'ta ri na ri', 'ele ri ora', 'ri ese ri', 'ome ri uru ri me')),
        None,
        ''),
    'i1o2w857nzt3': ('m',
        ('Reed', 16, 4, 2, 1, False, False),
        None,
        ''),
    'p1afp9bgxkea': ('m',
        ('Reed', 14, 4, 1, 1, False, True),
        ('Reed', 14, 4, 1, 1, True, True),
        'The amended mount sketch allows the stencil to be turned over.'),
    'oh8xy3ky5j5w': ('m',
        ('Reed', 14, 3, 2, 2, False, True),
        None,
        ''),
    'en2x2ld7gb88': ('l',
        ('Neri', 'refrain', 'ra', True, ('ra egi ra mo ra', 'ona ra ni', 'ra inu ra so ra', 'ise ra aru')),
        ('Neri', 'refrain', 'ra', True, ('ra egi ra mo ra', 'ona ra ni', 'ra inu ra so ra', 'tise ra aru')),
        'The opening word on line four regained its initial consonant in the transcription.'),
    'xfqwu1mn81jw': ('p',
        ('Spit', 30, 40, 'cm', 'envelope', 1, 120, ((9, 101), (133, 225), (249, 339), (378, 468), (508, 600))),
        None,
        ''),
    'xn35mbgzeons': ('e',
        ('Finch', 'night', 'delivery', 6, ((9, 6), (4, 2), (6, 5), (8, 6), (7, 3), (8, 5), (9, 6), (4, 6))),
        None,
        ''),
    'u1yjhwihki7g': ('e',
        ('Finch', 'evening', 'delivery', 4, ((5, 3), (7, 4), (10, 4), (6, 7), (9, 5), (6, 3))),
        None,
        ''),
    'phjll5ui785u': ('l',
        ('Neri', 'verse', 'ra', False, ('ra egi lo ra ne', 'to ra umi ra', 'ra le ra temi', 'ra amo so ra oki', 'tu ra san')),
        None,
        ''),
    'mhufwnkblcgq': ('m',
        ('Reed', 12, 3, 1, 1, True, False),
        None,
        ''),
    'dfyl5laewn5f': ('l',
        ('Neri', 'refrain', 'ra', False, ('me ra evi ra', 'to ra kumi ra san', 'ra to eme ra ini', 'ra opu ra tasu')),
        None,
        ''),
    'j21syhbrj4px': ('m',
        ('Reed', 12, 4, 1, 2, True, False),
        None,
        ''),
    'qc1j1sdn7j11': ('l',
        ('Neri', 'verse', 'ri', True, ('ri kemi na ri', 'opu ri ka ri', 'te ri timo', 'ri sa ma ri eba', 'sa ri opo')),
        None,
        ''),
    'avx9dcko27me': ('p',
        ('Spit', 25, 40, 'cm', 'envelope', 1, 100, ((8, 98), (122, 211), (231, 318))),
        None,
        ''),
    'xaeg6pd7kn16': ('g',
        ('Fen', 'east', 'neap', 'low', 20, False, ((0, 0), (11, 0), (13, 7), (7, 10), (0, 9)), (3, 2)),
        None,
        ''),
    'ftxf6qgswymm': ('e',
        ('Finch', 'evening', 'delivery', 4, ((4, 5), (7, 4), (4, 3), (8, 4), (9, 4), (6, 5), (7, 6), (5, 4))),
        None,
        ''),
    'mm6ker3qpnit': ('p',
        ('Spit', 25, 400, 'mm', 'crest', 1, 100, ((12, 93), (131, 215), (260, 340))),
        None,
        ''),
    'msd3tniu61nw': ('p',
        ('Cove', 25, 400, 'mm', 'envelope', 2, 100, ((20, 192), (236, 405), (461, 631))),
        ('Cove', 25, 400, 'mm', 'envelope', 2, 100, ((20, 192), (236, 405), (461, 639))),
        'The third echo was picked on a later frame when the film was rescored.'),
    'uh20zwt4kh1y': ('p',
        ('Spit', 20, 300, 'mm', 'envelope', 1, 120, ((15, 99), (135, 217), (252, 333), (375, 459))),
        None,
        ''),
    'l05ctfdxdmvz': ('l',
        ('Luma', 'verse', 'ri', False, ('lo ri ke ri', 'ri ebu me ri', 'ri to ri ena', 'ri ome sa ri opu', 'ri ke ri te')),
        None,
        ''),
    'g7qxuq06jibv': ('l',
        ('Neri', 'verse', 'ri', False, ('ri ope ri na', 'le ri eme ri', 'ri ori ri ke', 'mi ri asa ri', 'ki ri in ri ka')),
        None,
        ''),
    'qa0cd5q8nko4': ('m',
        ('Reed', 10, 3, 1, 1, False, False),
        None,
        ''),
    'mfguyucihemm': ('p',
        ('Cove', 30, 40, 'cm', 'envelope', 1, 120, ((9, 98), (128, 217), (244, 334), (370, 462), (501, 590))),
        None,
        ''),
    'mbx80pkuqizv': ('m',
        ('Willow', 12, 3, 2, 1, False, False),
        None,
        ''),
    'sfvp8dt1nk87': ('e',
        ('Finch', 'evening', 'collection', 4, ((6, 7), (4, 3), (8, 5), (8, 4), (6, 6), (5, 4))),
        None,
        ''),
    'dangu7ser74w': ('l',
        ('Luma', 'refrain', 'ra', False, ('ra ime sa ra pele', 'no ra evi ra', 'ra ato ra mu', 'ra mi se ra oso')),
        None,
        ''),
    'fxesrc2368pp': ('g',
        ('Fen', 'west', 'spring', 'high', 20, False, ((0, 0), (10, 0), (11, 5), (7, 9), (0, 8)), (2, 3)),
        None,
        ''),
    'hq0webnltbha': ('m',
        ('Willow', 15, 4, 1, 1, True, False),
        ('Willow', 15, 4, 2, 1, True, False),
        'The spacer drawing now requires two blank slots across every gap, including the join.'),
    'uzmaqaoqf8f3': ('e',
        ('Sable', 'evening', 'collection', 5, ((4, 4), (7, 3), (9, 5), (6, 5), (8, 6), (10, 5))),
        None,
        ''),
    'wa5wuqll0cbs': ('m',
        ('Reed', 14, 5, 1, 2, True, True),
        None,
        ''),
    'wzd0q9bhvfm3': ('p',
        ('Cove', 20, 30, 'cm', 'envelope', 2, 120, ((13, 189), (220, 392), (442, 615))),
        None,
        ''),
    'xiaa5n32bwn3': ('l',
        ('Neri', 'verse', 'ra', True, ('ra ino ra na ra', 'aso ra me', 'te ra ite ra', 'nu ra atu', 'pe ra emi ra se')),
        None,
        ''),
    'rvmn8rlbi9yq': ('m',
        ('Willow', 16, 4, 2, 1, True, False),
        None,
        ''),
    'xwb7vwjno29q': ('m',
        ('Reed', 12, 4, 1, 1, False, True),
        None,
        ''),
    'bt224wxeqap8': ('g',
        ('Mere', 'east', 'spring', 'high', 25, True, ((0, 0), (8, 0), (10, 6), (6, 8), (0, 7)), (2, 2)),
        None,
        ''),
    'j49r63qmbv3c': ('l',
        ('Luma', 'refrain', 'ra', True, ('me ra ese ra', 'ki ra ima ra elo', 'ra ori mu ra', 'asa ra to ra oli')),
        None,
        ''),
    'hcdd986yprdf': ('l',
        ('Luma', 'refrain', 'ri', False, ('ri ko ri ebi', 'ze ri anu', 'ri ta pe ri ome', 'ri um ri ke ri')),
        None,
        ''),
    'w3u70144fngr': ('e',
        ('Finch', 'morning', 'delivery', 4, ((7, 5), (8, 5), (4, 8), (2, 8), (6, 4), (8, 3))),
        None,
        ''),
    'gmgtxcnddz6m': ('g',
        ('Mere', 'west', 'spring', 'low', 25, True, ((0, 0), (15, 0), (14, 8), (10, 11), (7, 9), (0, 10)), (3, 3)),
        None,
        ''),
    'nlplhefsldew': ('g',
        ('Fen', 'east', 'spring', 'low', 20, True, ((0, 0), (12, 0), (15, 6), (8, 11), (0, 9)), (3, 2)),
        ('Fen', 'east', 'spring', 'low', 25, False, ((0, 0), (12, 0), (15, 6), (8, 11), (0, 9)), (3, 2)),
        'A measured scale bar replaces the inferred grid interval.'),
    'dzixvdx0hg0k': ('l',
        ('Neri', 'refrain', 'ri', False, ('ri eso ri ite', 'mu ri ke ri', 'ri ini be ri ot', 'ka ri ene ri epe')),
        None,
        ''),
    'eeow3ajxpmr2': ('m',
        ('Willow', 10, 3, 1, 2, True, False),
        None,
        ''),
    'jdjun1zj9csp': ('p',
        ('Spit', 25, 40, 'cm', 'envelope', 2, 100, ((16, 188), (233, 401), (448, 620))),
        None,
        ''),
}


def _rings(values):
    name, n, holes, blanks, step, flip, provisional = values
    # Position zero defines the mirror axis when the index matters.
    legal = 0
    representatives = set()
    for chosen in combinations(range(n), holes):
        if any(b - a <= blanks for a, b in zip(chosen, chosen[1:] + (n + chosen[0],))):
            continue
        legal += 1
        images = (tuple(sorted((s * x + shift) % n for x in chosen))
                  for s in ((1, -1) if flip else (1,))
                  for shift in range(0, n, step))
        representatives.add(min(images))
    turn = 'all rotations' if step == 1 else 'even-slot rotations'
    face = 'with flips' if flip else 'without flips'
    gap = 'one blank' if blanks == 1 else 'two blanks'
    scope = f'{name} stencil, {holes} punches in {n} slots, at least {gap} per circular gap, {turn} {face}'
    premise = {'mount': f'The drawing permits {turn} {face}.'} if provisional else {}
    claim = f'{scope} gives {len(representatives)} distinct patterns.'
    detail = f'Grouped {legal} labelled placements by their least images, testing the gap across the join too.'
    error = f'{scope}. The proposed labelled count fails the cyclic spacing test, including the gap across the join.'
    return legal, claim, detail, premise, error


def _ripple(values):
    name, depth, length, unit, marker, passes, fps, gates = values
    frames = sum(stop - start for start, stop in gates)
    reach = Fraction(length, 10 if unit == 'mm' else 1)
    speed = len(gates) * reach * passes * fps / frames
    path = 'direct' if passes == 1 else 'echo'
    scope = (f'{name} flume, {depth} mm depth, {length} {unit} reach, '
             f'{len(gates)} {path} {marker} transits at {fps} frames/s')
    premise = {}
    if marker == 'crest':
        premise['phase'] = 'The marked crest keeps its identity between timing marks.'
    if passes == 2:
        premise['reflection'] = 'One return path covers twice the reach with no end delay.'
    claim = f'{scope}. The pooled travel speed is {speed} cm/s.'
    detail = (f'Total path {len(gates)*reach*passes} cm over {frames} elapsed frame intervals. '
              'Timing uses stop minus start for each pass through the timing setup.')
    error = f'{scope}. Submitted elapsed frames disagree with the sum of stop minus start. An endpoint frame adds no extra interval.'
    return frames, claim, detail, premise, error


def _racks(values):
    name, shift, first, size, schedule = values
    stock = peak = 0
    for incoming, spaces in schedule:
        if first == 'collection':
            stock = max(0, stock - spaces)
        stock += incoming
        peak = max(peak, stock)
        if first == 'delivery':
            stock = max(0, stock - spaces)
    bays = (peak + size - 1) // size
    scope = f'{name} {shift}, {len(schedule)} cycles, {first} first, {size} tiles per bay'
    premise = {}
    if first == 'collection':
        premise['timing'] = 'Each cart leaves before the next delivery is unloaded in its cycle.'
    claim = f'{scope}. Starting empty, a peak of {peak} tiles requires a minimum of {bays} rack bays.'
    detail = 'Tracked the queue immediately after unloading in each cycle. Unused cart space expires.'
    error = f'{scope}. The peak inventory disagrees with the unloading counts. Check stock just after every delivery, before any later collection.'
    return peak, claim, detail, premise, error


def _songs(values):
    name, part, particle, link, lines = values
    phrases = (' '.join(lines),) if link else lines
    next_words = []
    for phrase in phrases:
        words = phrase.split()
        next_words.extend(b for a,b in zip(words, words[1:]) if a == particle)
    hits = sum(word[0] in 'aeiou' for word in next_words)
    mode = 'linked lines' if link else 'separate lines'
    scope = f'{name} {part}, {len(lines)} lines, {mode}, particle {particle}'
    premise = {'phrasing': 'The singer runs across all written line breaks.'} if link else {}
    claim = (f'{scope}. A vowel follows in {hits} of {len(next_words)} contexts with a successor, '
             f'an exact proportion of {Fraction(hits, len(next_words))}.')
    detail = 'Counted only the immediate following word in the phrase. Initial a, e, i, o and u count equally.'
    error = f'{scope}. The submitted vowel count fails a scan of the immediate successors in each phrase. All five vowels count, including u.'
    return hits, claim, detail, premise, error


def _charts(values):
    site, bank, tide, water, scale, inferred, coast, pond = values
    gross2 = abs(sum(x * v - y * u for (x,y),(u,v) in zip(coast, coast[1:] + coast[:1])))
    excluded = pond[0] * pond[1]
    area = Fraction((gross2 - 2 * excluded) * scale**2, 20000)
    mode = 'inferred' if inferred else 'measured'
    scope = f'{site} {bank} flat, {tide} tide at {water} water, {mode} grid of {scale} m'
    premise = {'scale': f'The survey interval is {scale} m on both axes.'} if inferred else {}
    claim = f'{scope}. Excluding the pond leaves {area} hectares exposed.'
    detail = (f'Closed the {len(coast)}-corner outline at {Fraction(gross2, 2)} grid squares '
              f'and subtracted {excluded} squares of pond before scaling.')
    error = f'{scope}. The proposed doubled area disagrees with the signed edge sum for all {len(coast)} corners, before pond subtraction.'
    return gross2, claim, detail, premise, error


_METHODS = {'m': _rings, 'p': _ripple, 'e': _racks, 'l': _songs, 'g': _charts}


def verdict(attempt_id, certificate, revised=False):
    """Return a fresh JSON-compatible check without consulting any other attempt."""
    if type(attempt_id) is not str or attempt_id not in _INPUTS or type(revised) is not bool:
        return {'status': 'unresolved', 'detail': 'Unknown calculation or invalid revision flag.'}
    method, original, replacement, reason = _INPUTS[attempt_id]
    changed = revised and replacement is not None
    wanted, claim, detail, premise, error = _METHODS[method](replacement if changed else original)
    prefix = reason + ' ' if changed else ''
    if type(certificate) is not int or certificate != wanted:
        return {'status': 'unresolved', 'detail': prefix + error}
    check = {'status': 'partial', 'detail': prefix + detail, 'verified_claim': claim}
    if premise:
        check.update(status='conditional', assumptions=premise)
    return check

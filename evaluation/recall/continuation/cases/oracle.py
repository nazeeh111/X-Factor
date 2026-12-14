"""Exact finite models. CASES stores inputs and reporting language only.

Each row gives the field, context, original input, replacement input if any,
then (claim and method) text for one or both checks. See README for units.
"""
from itertools import permutations, product

CASES = {
    'a6e5cfjikavs': (
        'composition', 'Long list, symmetric',
        (16, 10, '', 'fixed'),
        None,
        (
            ('Weight {n}, length {k}. The unrestricted reflection has {count} fixed points.',
             'Direct enumeration with the reversal test.'),
        ),
    ),
    'agh8qx8kkoyn': (
        'cut', 'Short linen, tour',
        (96, (34, 23, 12), 2, (15, 15, 11), (2, 4, 5), 0),
        None,
        (
            ('For the tour, {length} cm linen without a handling limit yields {points} points. The optimum {plan} leaves {tail} cm.',
             'Enumerated every legal mix.'),
        ),
    ),
    'aospsl72u30x': (
        'cut', 'Long linen, matinee with handling limit',
        (132, (34, 23, 12), 2, (22, 13, 9), (3, 4, 6), 4),
        None,
        (
            ('On {length} cm linen with room for {cap} pieces, {plan} maximizes matinee credit at {points} points. Tail length {tail} cm.',
             'Ranked by points, then material used, then counts starting with the longest piece.'),
        ),
    ),
    'avpnvd5xr5xw': (
        'cut', 'Long linen, evening',
        (132, (34, 23, 12), 2, (18, 17, 8), (3, 5, 4), 0),
        None,
        (
            ('Evening without a piece cap on {length} cm linen gives {points} points at {plan}. The offcut measures {tail} cm.',
             'The order sheet and physical length bound the search.'),
        ),
    ),
    'bgt4uotqpndt': (
        'light', 'Green comb, initial on-axis pilot',
        ((5, 6, 4, 3), (0, 1, 2, 3), 1, 0),
        None,
        (
            ('The green pilot through the comb gives {power} µW on axis.',
             'Summed the complex amplitudes before taking the squared norm.'),
        ),
    ),
    'bluihe1w8mwu': (
        'composition', 'Sixteen, symmetric',
        (16, 8, '', 'fixed'),
        None,
        (
            ('Fixed by the flip at weight {n} and length {k} — {count}.',
             'I kept a sequence only if reading back from its last term reproduced every entry. Equal neighbors are allowed throughout.'),
        ),
    ),
    'bqq60pq45g67': (
        'chant', 'Cloister, east opening',
        ('UUDHDU', 'UDHDUH', 1, 2, False),
        None,
        (
            ('All signs retained, the eastern opening of Cloister costs {cost} with {ways} cheapest paths.',
             'Every path consumes the opening on both sides.'),
        ),
    ),
    'c4hw9gn7qkh5': (
        'chant', 'Cloister, shortened east close',
        ('DDHUDU', 'DHUDDUH', 1, 2, True),
        None,
        (
            ('With the disputed final mark set aside, the east cadence of Cloister scores {cost}. Optimal paths total {ways}.',
             'Kept the entire reference ending.'),
        ),
    ),
    'cirmrgm9ho4p': (
        'composition', 'Sixteen, directed',
        (16, 8, '', 'ordered'),
        None,
        (
            ('With the ends distinguished, {count} strings of eight parts sum to sixteen.',
             'Enumerated every word over 1, 2 and 3 with that length and sum. Repetitions are free.'),
        ),
    ),
    'cxgwzil75s0l': (
        'chant', 'Bridge, east refrain',
        ('HUUDHD', 'UHDUDUD', 1, 2, False),
        None,
        (
            ('On the ink transcription with the ending retained, the east refrain of Bridge has {ways} optimal paths at cost {cost}.',
             'The full reading is independently transcribed. I charged {sub} per substitution.'),
        ),
    ),
    'd9gxnuc5k9uv': (
        'light', 'Green fan, noon',
        ((5, 8, 4, 1), (0, 1, 0, 3), 2, 0),
        None,
        (
            ('At noon the fan mask without a plate passed {power} µW into the central spot in green light.',
             'Net field ({x}, {y}). No shutter correction applied.'),
        ),
    ),
    'd9j2m49ystpq': (
        'composition', 'Weight fourteen, fixed points',
        (14, 8, '', 'fixed'),
        None,
        (
            ('{count} of the unrestricted compositions of fourteen into eight parts are palindromic.',
             'Compared each candidate with its reverse.'),
        ),
    ),
    'dbp8z9kd9mzj': (
        'cut', 'Short cotton, tour',
        (96, (32, 21, 13), 1, (15, 15, 11), (2, 4, 5), 0),
        None,
        (
            ('With no packing limit on the {length} cm cotton strip, the tour pays {points} points for {plan}. The tail is {tail} cm.',
             'The tour quotas still apply.'),
        ),
    ),
    'djc8s1bylp33': (
        'tour', 'Winter students, closing',
        ((('CABJ', 3), ('ABJC', 6), ('BCAJ', 6), ('JCAB', 3)), ''),
        None,
        (
            ('On the regular winter closing cards from students, {route} comes first among {ties} equally good tours. The minimum loss is {loss}.',
             'Used the filed batch of {voters} responses and broke ties alphabetically.'),
        ),
    ),
    'dme1q92i6de1': (
        'composition', 'Weight eighteen, ordered',
        (18, 8, '', 'ordered'),
        None,
        (
            ('At weight eighteen, the unrestricted ordered count for eight parts is {count}.',
             'All parts in the range one through three were allowed to repeat.'),
        ),
    ),
    'dmo6876tkk8o': (
        'chant', 'Bridge east refrain, rubbing read without the faint ending',
        ('HUUDHD', 'UHDUDUD', 1, 2, True),
        ('HUUDHD', 'UHUUDUD', 1, 2, True),
        (
            ('On the shortened rubbing of the eastern Bridge refrain the minimum is {cost} with {ways} optimal paths.',
             'Compared the rubbing with the exemplar, leaving aside its faint final stroke.'),
            ('On the corrected short reading of the Bridge refrain in the east rubbing the minimum is {cost} with {ways} paths.',
             'The faint last stroke remains excluded.'),
        ),
    ),
    'docabnglex2z': (
        'tour', 'Winter guides, preview',
        ((('BCJA', 6), ('CBAJ', 4), ('AJCB', 3), ('JACB', 4)), ''),
        None,
        (
            ('Ignoring addenda, the guides at the winter preview favor {route}. There are {loss} disagreements and {ties} best tour.',
             'All {voters} regular cards contribute their pairwise comparisons.'),
        ),
    ),
    'e2gs7f14tg5g': (
        'cut', 'Short hemp, matinee with handling limit',
        (96, (34, 22, 14), 2, (22, 13, 9), (3, 4, 6), 4),
        None,
        (
            ('Matinee hemp at the four-piece bench yields {points} points for {plan}. The tail is {tail} cm.',
             'Used the {length} cm roll.'),
        ),
    ),
    'edz67u9np8cs': (
        'light', 'Green fan, dusk',
        ((4, 8, 4, 1), (0, 1, 0, 3), 2, 0),
        None,
        (
            ('The bare fan gave {power} µW at dusk on the green line.',
             'Added all paths at the field level, including the quadrature terms.'),
        ),
    ),
    'f7fee2i32cg2': (
        'tour', 'Winter guides, opening',
        ((('ACJB', 4), ('CBJA', 5), ('BCJA', 2), ('JABC', 4)), ''),
        None,
        (
            ('The guides’ main winter opening ballot yields {route} at a cost of {loss} reversed pairs. Minimizer count {ties}.',
             'Checked the full rankings from {voters} guides.'),
        ),
    ),
    'f990pzderpmb': (
        'tour', 'Summer student pilot, route from first choices',
        ((('ABJC', 4), ('BCJA', 3), ('CBJA', 2), ('JBCA', 1)), ''),
        None,
        (
            ('The student pilot gives route {route}, with {loss} reversed pairs and {ties} optimum tours.',
             'All comparisons were included.'),
        ),
    ),
    'fr2fbdb3vl1x': (
        'chant', 'Cloister, shortened west close',
        ('DDHUDU', 'DDHUDUH', 1, 2, True),
        None,
        (
            ('The shortened west ending of Cloister has minimum cost {cost}, attained in {ways} way.',
             'I treated the last ink trace as extraneous and retained every sign in the exemplar.'),
        ),
    ),
    'fue0xmzd96k0': (
        'composition', 'Eighteen, ten parts, separated threes',
        (18, 10, '3', 'classes'),
        None,
        (
            ('With adjacent threes ruled out, the reversal quotient has {count} elements at length ten and weight eighteen.',
             'Lexicographic representative test.'),
        ),
    ),
    'g3i0cf2a9hmi': (
        'cut', 'Long cotton, evening',
        (132, (32, 21, 13), 1, (18, 17, 8), (3, 5, 4), 0),
        None,
        (
            ('On {length} cm of cotton, an evening order without a packing ceiling gives {points} points from {plan}, with {tail} cm spare.',
             'Compared all possible order quantities.'),
        ),
    ),
    'g50kxhu0ayq5': (
        'light', 'Green fan, noon with second path shifted',
        ((5, 7, 4, 1), (0, 1, 0, 3), 2, 2),
        None,
        (
            ('A half-wave delay on path {arm} gave {power} µW in the noon green fan exposure.',
             'Net quadratures ({x}, {y}). Gain {gain}.'),
        ),
    ),
    'gfiq6ysws1po': (
        'tour', 'Summer students, opening',
        ((('BJCA', 4), ('JCAB', 3), ('ABJC', 2), ('CAJB', 2)), ''),
        None,
        (
            ('For opening day in summer the main student batch gives {route} with {loss} pair disagreements. Minimizing orders total {ties}.',
             'Compared every full order on {voters} cards.'),
        ),
    ),
    'ggw4yp6wbfci': (
        'cut', 'Long cotton, evening with handling limit',
        (132, (32, 21, 13), 1, (18, 17, 8), (3, 5, 4), 5),
        None,
        (
            ('Limiting the long cotton to {cap} pieces for the evening gives {points} points. Layout {plan} leaves {tail} cm.',
             'Used the stated separation allowance between successive pieces.'),
        ),
    ),
    'gnmuhrdl4ph0': (
        'light', 'Red comb, dusk',
        ((8, 5, 5, 3), (0, 1, 2, 3), 3, 0),
        None,
        (
            ('Bare comb at dusk, red line — {power} µW on axis.',
             'Field components ({x}, {y}) before calibration.'),
        ),
    ),
    'gvbq4m4h6tky': (
        'light', 'Red fan, noon',
        ((8, 9, 3, 3), (0, 1, 2, 3), 4, 0),
        None,
        (
            ('With the fan left bare I measured {power} µW on the red line at noon.',
             'The central field components are {x} and {y}.'),
        ),
    ),
    'hgqwovhpr7mg': (
        'cut', 'Long cotton, tour',
        (132, (32, 21, 13), 1, (15, 15, 11), (2, 4, 5), 0),
        (132, (32, 21, 13), 1, (15, 16, 12), (2, 4, 5), 0),
        (
            ('Under the original tour rates the uncapped {length} cm cotton optimum is {plan}, earning {points} points and leaving {tail} cm.',
             'All quota-feasible mixes checked.'),
            ('The new rate card keeps {plan} optimal for the tour on long cotton. It now earns {points} points and leaves {tail} cm.',
             'Repriced medium and short pieces on the unrestricted {length} cm roll. Rechecked every feasible mix.'),
        ),
    ),
    'hmpm6z6aagnr': (
        'chant', 'Cloister, east close',
        ('DDHUDU', 'DHUDDUH', 1, 2, False),
        None,
        (
            ('The full eastern cadence of Cloister has cost {cost}. There are {ways} possible optimal alignments.',
             'Counted tied paths separately when they reach the same final cost.'),
        ),
    ),
    'hwkabmpof8ce': (
        'tour', 'Winter students, opening',
        ((('JACB', 6), ('ACJB', 4), ('ABCJ', 3), ('BJAC', 4)), ''),
        None,
        (
            ('Students at the winter opening favor {route} at {loss} reversed pairs, with {ties} optimal tour.',
             'The main return covers {voters} cards.'),
        ),
    ),
    'hz7e21d5rifw': (
        'cut', 'Evening order on short linen without a piece cap, revised separator',
        (96, (34, 23, 12), 1, (18, 17, 8), (3, 5, 4), 0),
        (96, (34, 23, 12), 2, (18, 17, 8), (3, 5, 4), 0),
        (
            ('At {trim} cm separation the {length} cm linen earns {points} points uncapped for the evening. Plan {plan} leaves {tail} cm.',
             'Applied the provisional separator width to each internal join.'),
            ('With {trim} cm at each join the evening optimum on short linen is {plan}, earning {points} points with {tail} cm spare.',
             'Recomputed the full feasible set without a packing ceiling.'),
        ),
    ),
    'i0orvr98l94c': (
        'composition', 'Long list, separated twos',
        (16, 10, '2', 'classes'),
        None,
        (
            ('There are {count} classes under reversal for sixteen split ten ways if twos cannot touch.',
             'Every eligible string was compared lexicographically with its reflected partner.'),
        ),
    ),
    'i4u6elg76txp': (
        'light', 'Violet fan, noon',
        ((8, 4, 4, 4), (0, 1, 2, 3), 2, 0),
        None,
        (
            ('Under violet illumination, the unmodified fan delivered {power} µW at noon.',
             'No shutter correction.'),
        ),
    ),
    'ikjcngbizdny': (
        'tour', 'Winter guides, closing',
        ((('JCBA', 4), ('CABJ', 2), ('BACJ', 6), ('JACB', 5)), ''),
        None,
        (
            ('The regular closing tally from winter guides gives {route}, with {loss} disagreements and {ties} optimal order.',
             'No late responses among these {voters} cards.'),
        ),
    ),
    'ing09euvaapf': (
        'cut', 'Short linen, matinee',
        (96, (34, 23, 12), 2, (22, 13, 9), (3, 4, 6), 0),
        None,
        (
            ('Matinee, unrestricted short linen. Mix {plan} is best at {points} points, with {tail} cm left.',
             'I used the {length} cm roll and the order quotas.'),
        ),
    ),
    'isbna1g3zlpn': (
        'tour', 'Summer families, preview',
        ((('CBJA', 4), ('BCAJ', 3), ('CJAB', 7), ('ABJC', 4)), ''),
        None,
        (
            ('The summer family preview gives {route} after tie breaking, at {loss} pair disagreements with {ties} optima.',
             'All {voters} regular responses counted.'),
        ),
    ),
    'it2wtdeorqj7': (
        'chant', 'Cloister, east refrain',
        ('HDUUHD', 'DUUHHD', 1, 2, False),
        None,
        (
            ('For the east copy of the Cloister refrain I find {ways} alignments at minimum penalty {cost}.',
             'Full reading at the usual substitution charge of {sub}.'),
        ),
    ),
    'iwqqdh8b6zw2': (
        'chant', 'Cloister, west close',
        ('DDHUDU', 'DDHUDUH', 1, 2, False),
        None,
        (
            ('Keeping the entire west cadence in the Cloister chant gives score {cost} in {ways} optimal alignment.',
             'Included the faint final sign. An unmatched sign on either side costs {gap}.'),
        ),
    ),
    'j9sqdrdmc6ax': (
        'composition', 'Eighteen in ten parts',
        (18, 10, '', 'ordered'),
        None,
        (
            ('The unrestricted ordered count at sum eighteen and length ten is {count}.',
             'Checked the full finite alphabet.'),
        ),
    ),
    'j9x7aj2af3lp': (
        'light', 'Violet fan, noon with plate',
        ((9, 4, 4, 4), (0, 1, 2, 3), 2, 2),
        None,
        (
            ('Violet light through the fan gave {power} µW at noon with the half-wave plate in arm {arm}.',
             'Added the fields after sign reversal.'),
        ),
    ),
    'jfa5wamyg9gq': (
        'tour', 'Summer guides, preview',
        ((('CJAB', 3), ('ABJC', 4), ('BCJA', 3), ('JABC', 5)), ''),
        None,
        (
            ('The regular guides’ preview in summer yields {route} with {loss} reversed pairs and {ties} optimum order.',
             'Scored the main batch of {voters} responses.'),
        ),
    ),
    'jh5wb7kv9sm2': (
        'light', 'Red fan, dusk',
        ((7, 8, 3, 3), (0, 1, 2, 3), 4, 0),
        None,
        (
            ('The dusk repeat through the unmodified fan gave {power} µW in red light.',
             'Same power convention, before background removal.'),
        ),
    ),
    'jogktv6isq8e': (
        'chant', 'Cloister, shortened east opening',
        ('UUDHDU', 'UDHDUH', 1, 2, True),
        None,
        (
            ('Omitting the weak last mark in the east opening of Cloister leaves {ways} optimal paths at cost {cost}.',
             'There are {signs} signs left in the copy. The exemplar is intact.'),
        ),
    ),
    'ju35mvo6xpnp': (
        'chant', 'Hill, east refrain',
        ('DHDUDU', 'DDUDU', 1, 2, False),
        None,
        (
            ('The east refrain in Hill gives a minimum of {cost} with {ways} optimal path.',
             'No signs were dropped.'),
        ),
    ),
    'kipclad0xwwd': (
        'cut', 'Long cotton, tour with handling limit',
        (132, (32, 21, 13), 1, (15, 15, 11), (2, 4, 5), 4),
        None,
        (
            ('For the tour at ordinary rates the four-piece bench gives {plan} on {length} cm of cotton. Yield {points} points, offcut {tail} cm.',
             'The transport limit applies to total pieces, separately from the order quotas.'),
        ),
    ),
    'km1du0sqgyrx': (
        'chant', 'Bridge, shortened west opening',
        ('UDDHUU', 'UDHHUUH', 1, 2, True),
        None,
        (
            ('The western Bridge opening gives cost {cost} with {ways} best alignments on the abridged reading.',
             'Suppressed only the faint last mark of the copy.'),
        ),
    ),
    'kzi2q259iaho': (
        'chant', 'Cloister, west opening',
        ('UUDHDU', 'UUDDU', 1, 2, False),
        None,
        (
            ('On the clean west transcription of the Cloister opening the minimum is {cost}. Number of best alignments — {ways}.',
             'Read all {signs} signs against the exemplar. Every gap costs {gap} and an altered contour costs {sub}.'),
        ),
    ),
    'ldcxzjbhkesm': (
        'chant', 'Bridge, east opening',
        ('UDDHUU', 'UHDUDU', 1, 2, False),
        None,
        (
            ('The eastern Bridge opening in full has cost {cost} and {ways} minimizing alignments.',
             'Scored all {signs} places in the copy.'),
        ),
    ),
    'llq6w6lf9vpm': (
        'light', 'Green comb, noon',
        ((7, 6, 6, 4), (0, 0, 1, 3), 1, 0),
        None,
        (
            ('Open comb in green light, noon. The central spot registered {power} µW.',
             'The four paths sum to ({x}, {y}) on the field axes. No plate was fitted.'),
        ),
    ),
    'ly5fsgqqsjzo': (
        'composition', 'Eighteen, separated threes',
        (18, 8, '3', 'ordered'),
        None,
        (
            ('{count} directed compositions survive at length eight and sum eighteen.',
             'A three can occur again after a smaller part, but never immediately. Opposite orientations are still distinguished.'),
        ),
    ),
    'lybc2v06cr44': (
        'chant', 'Bridge, west close',
        ('DDUUUH', 'DDHHU', 1, 2, False),
        None,
        (
            ('For the unabridged close of Bridge in the western hand, {ways} paths give the least cost of {cost}.',
             'I aligned all surviving signs including gaps at the boundaries. Changes cost {sub}.'),
        ),
    ),
    'm8ux2jrp0zdr': (
        'cut', 'Evening order, short cotton, first layout',
        (96, (32, 21, 13), 1, (18, 17, 8), (3, 5, 4), 0),
        None,
        (
            ('The evening order can earn {points} points on short cotton using {plan}, leaving {tail} cm.',
             'Checked the quotas and charged the separation between pieces.'),
        ),
    ),
    'mcxwh1xv8f6w': (
        'tour', 'Summer students, preview',
        ((('ACBJ', 5), ('CJBA', 4), ('BCJA', 3), ('JACB', 2)), ''),
        None,
        (
            ('At the summer preview the regular student cards favor {route}. Loss {loss} reversed pairs, with {ties} best order.',
             'Summed disagreements across {voters} cards, excluding addenda.'),
        ),
    ),
    'mnocz271xqf7': (
        'composition', 'Sixteen, symmetric with a restriction',
        (16, 8, '3', 'fixed'),
        None,
        (
            ('Among the restricted eight-part compositions of sixteen I find {count} palindromes.',
             'The test for adjacent threes includes the join at the center. Reflection fixes every retained word.'),
        ),
    ),
    'mv8imst7za7l': (
        'composition', 'Weight fourteen, directed',
        (14, 8, '', 'ordered'),
        None,
        (
            ('At sum fourteen the eight-part list has {count} entries before identifying reversals.',
             'The order matters, and no adjacency is excluded.'),
        ),
    ),
    'mxusr4jp87vv': (
        'light', 'Green comb, shutter',
        ((2, 1, 2, 1), (0, 3, 2, 1), 1, 0),
        None,
        (
            ('The green comb background with the shutter closed was {power} µW.',
             'Applied coherent addition to the residual stray fields at the sensor.'),
        ),
    ),
    'mxvmlc1vp17z': (
        'tour', 'Winter students, preview',
        ((('BJAC', 4), ('JCAB', 5), ('CBJA', 6), ('ABCJ', 3)), ''),
        None,
        (
            ('Winter preview, standard student tally. Route {route}, disagreement count {loss}, minimizing orders {ties}.',
             'I kept the {voters} regular cards.'),
        ),
    ),
    'n29x24jb3thd': (
        'chant', 'Hill, east close',
        ('DHHUUD', 'DDHHUD', 1, 2, False),
        None,
        (
            ('For the whole east cadence of Hill the cheapest score is {cost} and the path count is {ways}.',
             'The alignment includes both boundaries.'),
        ),
    ),
    'ngii7yastzls': (
        'cut', 'Long cotton, matinee',
        (132, (32, 21, 13), 1, (22, 13, 9), (3, 4, 6), 0),
        None,
        (
            ('Long cotton for the matinee yields {points} points with {plan}, leaving {tail} cm.',
             'No piece ceiling beyond the order quantities. Roll length {length} cm.'),
        ),
    ),
    'nrf9nszt5pt5': (
        'composition', 'Fourteen, separated threes',
        (14, 8, '3', 'classes'),
        None,
        (
            ('At total fourteen, eight entries with no neighboring threes yield {count} different lists up to reversal.',
             'Retained one orientation per orbit, including singletons.'),
        ),
    ),
    'o0y9lba33850': (
        'light', 'Green fan, shutter',
        ((2, 1, 3, 2), (0, 1, 2, 3), 2, 0),
        None,
        (
            ('Green background on the fan bench measured {power} µW with the beam shut off.',
             'This is the calibrated contribution of the residual field alone.'),
        ),
    ),
    'o1qkcqtl4yr6': (
        'cut', 'Short cotton, tour with handling limit',
        (96, (32, 21, 13), 1, (15, 15, 11), (2, 4, 5), 4),
        None,
        (
            ('Tour, {length} cm cotton, up to {cap} pieces. The best mix is {plan} at {points} points with {tail} cm left.',
             'Tested all feasible triples within the order sheet.'),
        ),
    ),
    'oikjyj884kqs': (
        'light', 'Red fan, noon with second path shifted',
        ((8, 8, 3, 3), (0, 1, 2, 3), 4, 2),
        None,
        (
            ('The noon plate exposure in red through the fan gave {power} µW for arm {arm}.',
             'Detector axes read ({x}, {y}) after inverting the second field.'),
        ),
    ),
    'p3r5y8x8r3kr': (
        'composition', 'Eighteen, separated threes and reflection',
        (18, 8, '3', 'fixed'),
        None,
        (
            ('With 33 banned, {count} sequences of weight {n} in {k} positions read the same from either end.',
             'Enumeration included the middle contact in the ban.'),
        ),
    ),
    'pazi06xm8sk8': (
        'light', 'Green comb, noon with plate',
        ((7, 6, 7, 4), (0, 0, 1, 3), 1, 3),
        None,
        (
            ('For the noon green line and comb mask I get {power} µW in the plate trial.',
             'Inserted the half-wave plate on the third path before adding the fields. This is the raw central power.'),
        ),
    ),
    'poxsmusu28kx': (
        'light', 'Red comb, noon with plate',
        ((8, 4, 5, 2), (0, 1, 2, 3), 3, 3),
        None,
        (
            ('The noon exposure through the comb under red illumination yielded {power} µW with the third path shifted by half a wave.',
             'Registered gain {gain}. Checked the plate sign before squaring.'),
        ),
    ),
    'qacqmznlvsuy': (
        'light', 'Red comb, shutter',
        ((4, 3, 2, 2), (0, 1, 2, 3), 3, 0),
        None,
        (
            ('Closing the shutter on the red comb setup left {power} µW at the center.',
             'Added the residual fields coherently.'),
        ),
    ),
    'qk8hxmbq2mh9': (
        'cut', 'Long linen, matinee',
        (132, (34, 23, 12), 2, (22, 13, 9), (3, 4, 6), 0),
        None,
        (
            ('The matinee can use {plan} on the long linen for {points} points. It leaves {tail} cm.',
             'The {length} cm trial used quotas only.'),
        ),
    ),
    'qphg6u926ce6': (
        'cut', 'Short linen, matinee with handling limit',
        (96, (34, 23, 12), 2, (22, 13, 9), (3, 4, 6), 4),
        None,
        (
            ('At most four pieces on {length} cm of linen give {points} matinee points from {plan}. The offcut is {tail} cm.',
             'A layout may fall short of the bench limit. I maximized points first.'),
        ),
    ),
    'qu9ao03ai4gq': (
        'chant', 'Hill, east opening',
        ('UUUDHH', 'UUDHHH', 1, 2, False),
        None,
        (
            ('The intact east opening of Hill costs {cost} in {ways} optimal alignments.',
             'Full collation.'),
        ),
    ),
    'quwdirc0i1b4': (
        'composition', 'First reversal-class tally for weight sixteen in eight parts',
        (16, 8, '', 'classes'),
        None,
        (
            ('There are {count} reversal classes before any joins are excluded.',
             'Canonical representatives are the lesser of a word and its reverse, with equality admitted.'),
        ),
    ),
    'r2w9h5s3fotq': (
        'cut', 'Short cotton, matinee',
        (96, (32, 21, 13), 1, (22, 13, 9), (3, 4, 6), 0),
        None,
        (
            ('The matinee quotas alone give an optimum of {points} points on {length} cm of cotton. The {plan} layout leaves {tail} cm.',
             'All feasible mixes were compared at the regular rates.'),
        ),
    ),
    'r8rzdul3w4wr': (
        'chant', 'Bridge, west refrain',
        ('HUUDHD', 'HUDDHD', 1, 2, False),
        ('HUUDHD', 'HUDDHD', 1, 3, False),
        (
            ('The full west refrain in Bridge scores {cost} with {ways} optimal alignments at change cost {sub}.',
             'The gap tariff is {gap}.'),
            ('The minimum for the intact Bridge refrain in the west copy is still {cost}, now with {ways} optimal alignments.',
             'Raising a substitution to {sub} leaves the submitted minimum valid. Gaps still cost {gap} each.'),
        ),
    ),
    'rmwnjqbe85s8': (
        'composition', 'Weight eighteen, palindromes',
        (18, 8, '', 'fixed'),
        None,
        (
            ('Mirror test on {k} entries totalling {n} gave {count} fixed words.',
             'Checked equality across all matched positions. There is no extra local rule.'),
        ),
    ),
    'roz2bocm7ocs': (
        'composition', 'Sixteen, separated threes',
        (16, 8, '3', 'ordered'),
        None,
        (
            ('The count with an orientation is {count} for {n} in {k} slots if consecutive threes are disallowed.',
             'Rejected every occurrence of 33, including at either end.'),
        ),
    ),
    'rpmoao6hdgxs': (
        'cut', 'Long linen, tour with handling limit',
        (132, (34, 23, 12), 2, (15, 15, 11), (2, 4, 5), 5),
        None,
        (
            ('Restricting the tour to {cap} pieces on {length} cm linen gives {plan}, worth {points} points with {tail} cm to spare.',
             'Each neighboring pair costs {trim} cm of stock.'),
        ),
    ),
    'rsbzw5rwraef': (
        'composition', 'Long list, unrestricted',
        (16, 10, '', 'ordered'),
        None,
        (
            ('Using ten parts and no extra exclusions, I get {count} ordered decompositions of sixteen.',
             'Both orientations enter when they differ.'),
        ),
    ),
    'sav7iqan3gef': (
        'chant', 'Bridge, west opening',
        ('UDDHUU', 'UDHHUUH', 1, 2, False),
        None,
        (
            ('Bridge song, western opening with every mark. Minimum {cost}, multiplicity {ways}.',
             'Aligned the complete copy at {gap} per gap and {sub} per substitution.'),
        ),
    ),
    'scw5ldrdhsnd': (
        'chant', 'Bridge, shortened west refrain',
        ('HUUDHD', 'HUDDHD', 1, 3, True),
        None,
        (
            ('With the last mark ignored, the west refrain of Bridge has penalty {cost} and {ways} best paths.',
             'Used the higher substitution charge of {sub} throughout the passage.'),
        ),
    ),
    'sq64bjhwnvfa': (
        'cut', 'Long linen, tour',
        (132, (34, 23, 12), 2, (15, 15, 11), (2, 4, 5), 0),
        None,
        (
            ('Tour on the long linen, ordinary rates with no handling ceiling. Mix {plan} brings {points} points and leaves {tail} cm.',
             'Checked against {length} cm stock and all order quotas.'),
        ),
    ),
    't4zxrr9hmnit': (
        'light', 'Green comb, dusk',
        ((7, 7, 6, 4), (0, 0, 1, 3), 1, 0),
        None,
        (
            ('At dusk I repeated the green exposure with the comb left bare. The on-axis result was {power} µW.',
             'Squared norm of the phasor sum, with gain {gain}.'),
        ),
    ),
    't67fwij9225v': (
        'cut', 'Short hemp, tour',
        (96, (34, 22, 14), 2, (15, 15, 11), (2, 4, 5), 0),
        None,
        (
            ('The tour takes {plan} from {length} cm hemp with no piece ceiling. Value {points} points, remnant {tail} cm.',
             'All quota-feasible mixes tested.'),
        ),
    ),
    'tgezopb5q6gl': (
        'tour', 'Summer families, closing',
        ((('JCBA', 2), ('ACBJ', 5), ('CJAB', 5), ('ABJC', 3)), ''),
        None,
        (
            ('The summer close for the family panel gives {route} at {loss} disagreements, with {ties} best route.',
             'Regular batch of {voters} cards.'),
        ),
    ),
    'ua60ye9knf0q': (
        'cut', 'Short cotton, matinee with handling limit',
        (96, (32, 21, 13), 1, (22, 13, 9), (3, 4, 6), 4),
        None,
        (
            ('For the matinee on short cotton the bench limit gives {plan}, worth {points} points with {tail} cm unused.',
             'Retained layouts of at most {cap} pieces before breaking ties on waste.'),
        ),
    ),
    'uflr4k1p2oic': (
        'tour', 'Summer students, opening with addendum',
        ((('BJCA', 4), ('JCAB', 3), ('ABJC', 2), ('CAJB', 2)), 'CJAB'),
        None,
        (
            ('If the late student card counts at the summer opening, {route} wins with {loss} disagreements. Number of minimizing orders — {ties}.',
             'Added the extra ranking once to make {voters} cards.'),
        ),
    ),
    'ujcjo3iyw0yo': (
        'chant', 'Cloister, west copy, first opening transcription',
        ('UUDHDU', 'UDHDUU', 1, 2, False),
        None,
        (
            ('The preliminary west opening costs {cost}, with {ways} minimizing paths.',
             'All alignments admitted.'),
        ),
    ),
    'uqukt3e6qqqj': (
        'cut', 'Short hemp, matinee',
        (96, (34, 22, 14), 2, (22, 13, 9), (3, 4, 6), 0),
        None,
        (
            ('The {length} cm hemp roll under matinee quotas alone yields {points} points with {plan} and leaves {tail} cm.',
             'No separate packing restriction.'),
        ),
    ),
    'utkga5qi6pmk': (
        'composition', 'Weight eighteen, reversal quotient',
        (18, 8, '', 'classes'),
        (18, 8, '2', 'classes'),
        (
            ('At total {n} the {k}-part list gives {count} classes up to reversal, with unrestricted joins.',
             'I retained the first orientation in dictionary order, counting a palindrome once.'),
            ('The corrected adjacency rule leaves {count} reversal classes of eight-part compositions of eighteen.',
             'Rechecked the least representative. Only adjacent twos are forbidden, and the filter applies in either direction.'),
        ),
    ),
    'vdyg9o6lsk21': (
        'tour', 'Winter students, preview with addendum',
        ((('BJAC', 4), ('JCAB', 5), ('CBJA', 6), ('ABCJ', 3)), 'BJCA'),
        None,
        (
            ('With the extra winter preview card the student panel selects {route}, at loss {loss} and {ties} optimum order.',
             'Total {voters} responses after the late arrival.'),
        ),
    ),
    'w2w6mz4e2rpb': (
        'chant', 'Bridge, shortened east close',
        ('DDUUUH', 'DUUUHUD', 1, 2, True),
        None,
        (
            ('The east copy of the Bridge cadence gives {ways} optimal paths at score {cost} after trimming the faint mark.',
             'Only the final sign of the copy was omitted.'),
        ),
    ),
    'w914r3hytx0w': (
        'tour', 'Summer students, closing',
        ((('JABC', 6), ('AJBC', 4), ('BCJA', 4), ('CJAB', 3)), ''),
        None,
        (
            ('The summer closing student panel gives {route}. There are {loss} reversed comparisons and {ties} minimizing route.',
             'Used the regular {voters} responses only.'),
        ),
    ),
    'wanfdnudc779': (
        'tour', 'Summer guides, preview with addendum',
        ((('CJAB', 3), ('ABJC', 4), ('BCJA', 3), ('JABC', 5)), 'BCJA'),
        None,
        (
            ('Counting the late preview ballot for the summer guides gives {route}. Loss {loss} and {ties} best route.',
             'Ranked all orders across the expanded batch of {voters} cards.'),
        ),
    ),
    'wjg8jd4s6k4x': (
        'composition', 'Long list, separated threes',
        (16, 10, '3', 'classes'),
        None,
        (
            ('Up to reversal the ten-part compositions of sixteen give {count} classes under the local exclusion.',
             'Here I removed double threes before choosing orbit representatives. Double twos were permitted.'),
        ),
    ),
    'wkj7ac72sd2q': (
        'light', 'Violet fan, dusk',
        ((9, 5, 4, 4), (0, 1, 2, 3), 2, 0),
        None,
        (
            ('The bare fan at dusk gave {power} µW on the violet line.',
             'Calibrated central intensity.'),
        ),
    ),
    'wvb68xzvoiip': (
        'tour', 'Summer guides, closing',
        ((('ACJB', 2), ('JACB', 7), ('CJAB', 4), ('AJCB', 2)), ''),
        None,
        (
            ('For the guides at the summer close, regular cards give {route} at {loss} disagreements. Number of optimal routes — {ties}.',
             'Checked every itinerary on the {voters} responses.'),
        ),
    ),
    'xk0qra9kxvhm': (
        'tour', 'Winter guides, closing with addendum',
        ((('JCBA', 4), ('CABJ', 2), ('BACJ', 6), ('JACB', 5)), 'BCJA'),
        None,
        (
            ('Taking the late card at the winter close leaves the guides with {ties} tied routes at loss {loss}. The alphabetical choice is {route}.',
             'The expanded tally contains {voters} rankings.'),
        ),
    ),
    'xngew89yydo5': (
        'tour', 'Summer families, opening',
        ((('AJBC', 5), ('CBAJ', 3), ('JACB', 6), ('BJAC', 1)), ''),
        None,
        (
            ('At the summer opening the regular family cards give {route}. Reversed pairs {loss}, optimal orders {ties}.',
             'Included {voters} full rankings.'),
        ),
    ),
    'xp13tfmxqm2r': (
        'composition', 'Weight fourteen in eight parts, corrected rule for reversal classes',
        (14, 8, '', 'classes'),
        (14, 8, '1', 'classes'),
        (
            ('Free repetition gives {count} orbits at weight {n} and length {k}.',
             'The initial quotient used reversal alone.'),
            ('After the join correction I count {count} reversal classes for fourteen in eight positions.',
             'The two orientations obey the same prohibition on neighboring ones.'),
        ),
    ),
    'xqalnsh7pgl0': (
        'chant', 'Cloister, west refrain',
        ('HDUUHD', 'HDUHDH', 1, 2, False),
        None,
        (
            ('Cloister refrain from the west copy — cost {cost}, optimal paths {ways}.',
             'The full reading was scored from end to end.'),
        ),
    ),
    'xzwkf2zxxvht': (
        'tour', 'Summer guides, opening',
        ((('BCJA', 6), ('CAJB', 4), ('JACB', 3), ('BCAJ', 2)), ''),
        ((('BCJA', 6), ('CAJB', 4), ('JACB', 4), ('BCAJ', 2)), ''),
        (
            ('Opening day in summer gives the guides {route} at loss {loss}. Minimizing tours number {ties}.',
             'Used the original tally of {voters} regular cards.'),
            ('The corrected opening tally for the summer guides still selects {route}, now at loss {loss} with {ties} minimizing orders.',
             'The regular batch has {voters} cards after correcting a frequency. Alphabetical order settles any tie.'),
        ),
    ),
    'y5p8z6q30m4y': (
        'light', 'Red fan, shutter',
        ((1, 2, 2, 1), (0, 1, 2, 3), 4, 0),
        None,
        (
            ('A closed shutter left {power} µW of red background on the fan bench.',
             'Summed residual fields at the center.'),
        ),
    ),
    'yd322lh9vkjx': (
        'tour', 'Winter closing, student recount with the late card',
        ((('CABJ', 3), ('ABJC', 6), ('BCAJ', 6), ('JCAB', 3)), 'JBCA'),
        ((('CABJ', 3), ('ABJC', 9), ('BCAJ', 6), ('JCAB', 3)), 'JBCA'),
        (
            ('With the late card the winter closing student batch chooses {route}, with {loss} reversed comparisons and {ties} best order.',
             'The supplementary ledger covers {voters} rankings.'),
            ('Recounting the winter closing addendum gives {route}, {loss} disagreements and {ties} best route.',
             'Scored the amended supplementary ledger with the extra card.'),
        ),
    ),
    'yed9yj84mt89': (
        'cut', 'Short linen, evening with handling limit',
        (96, (34, 23, 12), 2, (18, 17, 8), (3, 5, 4), 4),
        None,
        (
            ('The evening job gives {points} points and a {tail} cm remnant on short linen, using {plan} under the handling rule.',
             'On {length} cm stock I allowed {trim} cm per join and no more than {cap} pieces.'),
        ),
    ),
    'yj6pk6804aqi': (
        'light', 'Red comb, noon',
        ((8, 5, 5, 2), (0, 1, 2, 3), 3, 0),
        None,
        (
            ('Red line through the unmodified comb at noon gave {power} µW.',
             'No background was subtracted. Summed the quadratures, then applied gain {gain} to their squared norm.'),
        ),
    ),
    'ytk3un6mx70o': (
        'light', 'Red comb, dusk with plate',
        ((8, 5, 5, 3), (0, 1, 2, 3), 2, 3),
        ((8, 5, 5, 3), (0, 1, 2, 3), 3, 3),
        (
            ('The red comb dusk exposure with a plate in arm {arm} reads {power} µW.',
             'Converted squared field strength with gain {gain}.'),
            ('After correcting the gain, the red comb at dusk gives {power} µW with the phase plate.',
             'Field sum ({x}, {y}) still holds. The calibration now assigns {gain} µW per unit of squared field, with the third arm inverted.'),
        ),
    ),
    'ytrjr6bhduua': (
        'composition', 'Eighteen, ten parts, symmetric',
        (18, 10, '', 'fixed'),
        None,
        (
            ('There are {count} fixed words under reversal among the unrestricted ten-part splits of eighteen.',
             'Kept the palindromes.'),
        ),
    ),
    'yxmp641ejqk2': (
        'light', 'Green fan at noon with the half-wave plate in path three',
        ((5, 9, 7, 1), (0, 1, 0, 3), 2, 3),
        ((5, 9, 7, 1), (0, 2, 0, 3), 2, 3),
        (
            ('On axis the green fan gave {power} µW at noon with the third arm shifted.',
             'Used the recorded phase of each path and inverted the selected one.'),
            ('The revised phase log gives {power} µW through the green fan with the third arm shifted at noon.',
             'Recomputed the signed components.'),
        ),
    ),
    'zdzdhf0i80od': (
        'light', 'Red fan, noon with third path shifted',
        ((8, 8, 3, 3), (0, 1, 2, 3), 4, 3),
        None,
        (
            ('With the half-wave plate moved to path three, the red fan reading at noon was {power} µW.',
             'On-axis field ({x}, {y}). Applied the power scale after vector addition.'),
        ),
    ),
    'ztm7qf60vil8': (
        'chant', 'Bridge, east close',
        ('DDUUUH', 'DUUUHUD', 1, 2, False),
        None,
        (
            ('Minimum cost {cost} for the full close of the eastern Bridge song. It is attained by {ways} paths.',
             'The final sign is included.'),
        ),
    ),
}


def _composition(d):
    weight, size, ban, statistic = d
    # The supplied lengths are even. Join half-words whose masses add up.
    halves = {}
    for h in product("123", repeat=size//2):
        halves.setdefault(sum(map(int, h)), []).append("".join(h))
    words = []
    for mass, prefixes in halves.items():
        for left in prefixes:
            for right in halves.get(weight-mass, ()):
                w = left + right
                if ban and ban * 2 in w:
                    continue
                if statistic == "fixed" and w != w[::-1]:
                    continue
                if statistic == "classes" and w > w[::-1]:
                    continue
                words.append(w)
    scope = {"forbidden_join": ban + ban} if ban else {}
    return min(words), dict(count=len(words), n=weight, k=size, ban=ban), scope


def _light(d):
    amplitudes, quarter_turns, gain, shifted = d
    x = y = 0
    for j, (a, q) in enumerate(zip(amplitudes, quarter_turns), 1):
        dx, dy = ((a, 0), (0, a), (-a, 0), (0, -a))[(q + 2 * (j == shifted)) % 4]
        x, y = x + dx, y + dy
    scope = {"half_wave_plate_in_path": shifted} if shifted else {}
    return f"{x},{y}", dict(x=x, y=y, power=gain * (x*x + y*y), gain=gain, arm=shifted), scope


def _cut(d):
    length, widths, trim, points, quotas, limit = d
    plans = []
    for p in product(*(range(q + 1) for q in quotas)):
        n = sum(p)
        if not n or (limit and n > limit):
            continue
        used = sum(c*w for c, w in zip(p, widths)) + (n - 1) * trim
        if used <= length:
            plans.append((sum(c*v for c, v in zip(p, points)), used, p))
    total, used, counts = max(plans)
    scope = {"piece_limit": limit} if limit else {}
    pattern = "/".join(map(str, counts))
    return pattern, dict(plan=pattern, points=total, length=length, tail=length-used,
                         cap=limit, trim=trim, parts=sum(counts)), scope


def _chant(d):
    exemplar, copy, gap, change, omit = d
    b = copy[:-1] if omit else copy
    # Each path is distinguished by the sequence of its moves.
    t = {(0, 0): (0, 1)}
    for i in range(len(exemplar)+1):
        for j in range(len(b)+1):
            if not i+j:
                continue
            edges = []
            if i:
                edges.append((t[i-1, j], gap))
            if j:
                edges.append((t[i, j-1], gap))
            if i and j:
                edges.append((t[i-1, j-1], change * (exemplar[i-1] != b[j-1])))
            cost = min(score + fee for (score, _), fee in edges)
            t[i, j] = cost, sum(m for (score, m), fee in edges if score+fee == cost)
    best, paths = t[len(exemplar), len(b)]
    scope = {"copy_ending": "leave out the faint final sign"} if omit else {}
    return best, dict(cost=best, ways=paths, sub=change, gap=gap, signs=len(b)), scope


def _loss(order, ballots):
    return sum(freq for row, freq in ballots
               for i, a in enumerate(order) for b in order[i+1:]
               if row.index(a) > row.index(b))


def _tour(d):
    batch, late = d
    cards = batch + ((late, 1),) if late else batch
    choices = [(_loss(p, cards), "".join(p)) for p in permutations("ABCJ")]
    loss, route = min(choices)
    scope = {"include_late_card": late} if late else {}
    return route, dict(route=route, loss=loss, voters=sum(m for _, m in cards),
                       ties=sum(t == loss for t, _ in choices)), scope


_SOLVE = {"composition": _composition, "light": _light, "cut": _cut,
          "chant": _chant, "tour": _tour}


def _reason(field, data, given, answer, original):
    if field == "composition":
        n, k, ban, statistic = data
        if len(given) != k or set(given) - set("123"):
            return "The proposed first word has the wrong size or a part outside the allowed set."
        if sum(map(int, given)) != n:
            return "The proposed first word has the right length but its parts do not sum to the required weight."
        if ban and ban * 2 in given:
            return f"The representative contains the forbidden join {ban+ban}. The class count loses its witness."
        if statistic == "fixed" and given != given[::-1]:
            return "The witness changes under reversal."
        if statistic == "classes" and given > given[::-1]:
            return "The reverse comes first in this class."
        return "An earlier admissible word exists."
    if field == "light":
        amplitudes, phases, gain, shifted = data
        if phases != original[1]:
            arm = next(i+1 for i, (q, old) in enumerate(zip(phases, original[1])) if q != old)
            return f"With the phase log corrected on path {arm}, the vector sum misses the certified field. The power reading is withdrawn."
        x, y = map(int, answer.split(","))
        if given == f"{sum(amplitudes)},0" and (x, y) != (sum(amplitudes), 0):
            return "Adding the magnitudes as positive real fields ignores the phase offsets. The signed quadratures disagree."
        return "The proposed quadratures fail coherent addition."
    if field == "cut":
        length, widths, trim, prices, quotas, limit = data
        if len(given) == 5 and given[1::2] == "//" and all(c in "0123456789" for c in given[::2]):
            p = tuple(map(int, given[::2]))
            bare = sum(c*w for c,w in zip(p,widths))
            used = bare + trim * (sum(p)-1)
            if bare <= length < used:
                return f"The pieces alone fit. Allowing {trim} cm between neighboring pieces puts the layout {used-length} cm over the roll length."
            if used > length:
                return "The layout exceeds the stock length."
            if any(v > q for v, q in zip(p, quotas)):
                return "The layout exceeds an order quota."
            if limit and sum(p) > limit:
                return "The piece limit excludes this layout."
        return "No matching optimum under the stated cutting and tie rules."
    if field == "chant":
        a, b, gap, fee, omit = data
        if original[1] != b:
            i = next(j+1 for j, (x,y) in enumerate(zip(original[1], b)) if x != y)
            return f"After the copy was reread at sign {i}, the old minimum disagrees with the alignment table."
        b = b[:-1] if omit else b
        if len(a) == len(b) and given == fee * sum(x != y for x,y in zip(a,b)):
            return "Pairing signs strictly by position overcharges this passage. Allowing gaps gives a cheaper alignment."
        return "The asserted minimum is inconsistent with the allowable moves."
    batch, late = data
    cards = batch + ((late, 1),) if late else batch
    if sorted(given) == list("ABCJ"):
        diff = _loss(given, cards) - _loss(answer, cards)
        if diff > 0:
            if original[0] != batch:
                return f"With corrected card frequencies the submitted tour now incurs {diff} avoidable pair disagreements."
            first = sorted("ABCJ", key=lambda x: -sum(n for s,n in cards if s[0] == x))
            if given == "".join(first):
                return f"Sorting by first choices leaves {diff} extra reversed pairs. Later preferences change the optimum."
            return "A different tour incurs fewer pair disagreements."
        return "This tied route fails the alphabetical tie break."
    return "The route must visit each gallery exactly once."


def verdict(attempt_id, certificate, revised=False):
    """Recompute for the selected input. Never consult a prior verdict."""
    if type(attempt_id) is not str or attempt_id not in CASES:
        return {"status": "unresolved", "detail": "Unregistered attempt."}
    field, label, original, changed, reports = CASES[attempt_id]
    index = int(bool(revised) and changed is not None)
    data = changed if index else original
    kind = int if field == "chant" else str
    if type(certificate) is not kind:
        return {"status": "unresolved", "detail": f"{label}. Wrong certificate type."}
    expected, values, assumptions = _SOLVE[field](data)
    if certificate != expected:
        why = _reason(field, data, certificate, expected, original)
        return {"status": "unresolved", "detail": f"{label}. {why}"}
    claim, method = reports[index]
    result = {"status": "partial", "detail": method.format(**values),
              "verified_claim": claim.format(**values)}
    if assumptions:
        result.update(status="conditional", assumptions=assumptions)
    return result

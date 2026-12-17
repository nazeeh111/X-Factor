"""Exact finite instance checks. All inputs are literal, one profile per study."""

from fractions import Fraction
from math import gcd

_PROFILES = {
    'fy3i4pqe4m': ('lattice', 11, 9),
    'wedaxd1gg1': ('lattice', 11, 5),
    'ygdejxe16v': ('coating', 3, 3, True),
    'cz09kjzvhn': ('script', 'CV', 'VCV'),
    'gg8w0fuaxo': ('optics', (8, 7, 4, 2, 1)),
    'n8w65lpwyu': ('script', 'VC', 'VCV'),
    'lpuch63qxj': ('lattice', 9, 7),
    'lpmqh8xtcd': ('coating', 3, 3, False),
    'ip751pqgjq': ('lattice', 9, 5),
    'ut4zrw8dea': ('optics', (1, 2, 5, 7, 8)),
    'xya25im2bk': ('optics', (1, 2, 5, 7, 8), (8, 7, 4, 2, 1)),
    'yftn7i8i11': ('coating', 2, 2, False),
    'arnns3ffbh': ('script', 'CV', 'VC'),
    'tv5al5ttqm': ('lattice', 11, 7),
    'c8joijc7kt': ('coating', 3, 2, False),
    'vu91eqvu8f': ('coating', 2, 3, False),
    'truoxvjkbm': ('optics', (8, 7, 4, 2, 1), (6, 3, 2, 5, 7)),
    'ntr4827638': ('optics', (1, 2, 5, 7, 8), (6, 3, 2, 5, 7)),
    'r3746j9425': ('script', 'VC', 'CVC'),
    'v2rzmuxeuy': ('script', 'CV', 'CVC'),
}

_INPUTS = {
    'k6re4hcilg': ('c8joijc7kt', 45, 'matte', ((41, 40, 40, 48, 44, 45, 43, 46, 49, 48, 39, 39, 43, 42, 40, 43, 49, 41, 50, 47, 39, 46, 44, 41, 42), (39, 42, 45, 40, 42, 40, 47, 44, 51, 51, 40, 41, 42, 40, 50, 51, 39, 41, 50, 39, 45, 44, 51, 41, 39)), None),
    'vfo49vkz7v': ('tv5al5ttqm', -3, '', (8,), None),
    'hcsnxlefe6': ('v2rzmuxeuy', 'base', '', ('CVVCVCCCCCCVVCC',), None),
    'ugzn7d7dlq': ('n8w65lpwyu', 'rim', 'consonant', ('CVVVCVCVVVCC', 'CVVVCVCVVVCV'), None),
    'hswhjm0eyu': ('ut4zrw8dea', 2, '', ((9, 10, 7, 13, 9),), None),
    'ezw36cuewb': ('yftn7i8i11', 25, '', ((20, 21, 28, 19, 29, 22, 24, 24, 28, 21, 25, 27, 19, 20, 25, 21, 26, 27, 19, 22, 27, 28, 22, 25, 26),), None),
    'qz7jawik4w': ('lpmqh8xtcd', 40, '', ((40, 46, 42, 34, 37, 34, 41, 43, 40, 45, 39, 43, 43, 41, 37, 41, 43, 42, 45, 46, 37, 34, 46, 45, 42),), ((40, 46, 42, 34, 37, 34, 41, 43, 40, 45, 39, 43, 43, 41, 37, 41, 43, 42, 45, 46, 37, 34, 46, 45, 44),)),
    'oxdr6aie1p': ('c8joijc7kt', 35, '', ((35, 40, 35, 35, 39, 40, 29, 40, 41, 29, 38, 35, 31, 41, 41, 29, 33, 40, 30, 35, 36, 29, 30, 36, 32),), None),
    'f7t88hanc7': ('n8w65lpwyu', 'shoulder', '', ('VCVVVVCCVVCCVVV',), None),
    'h6jp0dyw2q': ('arnns3ffbh', 'shoulder', '', ('CVCCCCCVVCVCVCC',), None),
    'i7czhtjc9f': ('cz09kjzvhn', 'belly', '', ('VVVVCVCCVVVCCVC',), ('CVVVCVCCVVVCCVC',)),
    'in4wa3l8t9': ('gg8w0fuaxo', 6, 'tungsten', ((12, 12, 10, 10, 15), (13, 8, 20, 24, 26)), None),
    'mofrthrnrx': ('v2rzmuxeuy', 'belly', 'vowel', ('CCCCVCVCVCCV', 'CCCCVVVCVCCV'), None),
    'si3o7t1e9f': ('lpuch63qxj', -1, 'higher', (8, 12), None),
    'n0l28l929s': ('ip751pqgjq', -2, 'lower', (5, 11), None),
    'd9bqqqe5h0': ('ut4zrw8dea', 1, 'daylight', ((11, 12, 6, 10, 11), (10, 7, 11, 12, 12)), None),
    'rgyri172hg': ('ygdejxe16v', 40, 'matte', ((40, 41, 45, 43, 41, 41, 44, 36, 40, 46, 37, 42, 34, 40, 42, 41, 39, 38, 41, 37, 38, 35, 40, 36, 38), (35, 44, 40, 41, 45, 40, 37, 38, 46, 37, 46, 38, 34, 34, 39, 36, 35, 38, 44, 38, 35, 38, 45, 46, 37)), None),
    'ljyexjyszu': ('yftn7i8i11', 30, '', ((36, 29, 36, 29, 36, 34, 30, 25, 31, 32, 34, 35, 31, 26, 24, 33, 27, 32, 25, 35, 36, 26, 32, 25, 28),), None),
    'to5ldzyf09': ('arnns3ffbh', 'base', 'consonant', ('CCVCCCVCCCVCCV', 'CCVCVCVCCCVCCV'), None),
    'pxut1520p7': ('vu91eqvu8f', 25, 'matte', ((31, 27, 27, 29, 20, 19, 27, 28, 21, 29, 27, 25, 22, 26, 25, 31, 26, 27, 23, 28, 28, 25, 31, 28, 20), (31, 21, 30, 28, 27, 29, 23, 26, 27, 30, 21, 28, 26, 20, 30, 21, 21, 23, 22, 26, 23, 28, 21, 25, 26)), None),
    'miuerxduib': ('ntr4827638', 4, 'daylight', ((16, 17, 16, 9, 12), (10, 7, 10, 17, 14)), None),
    'git5uxo1ld': ('cz09kjzvhn', 'handle', 'consonant', ('CVCCVCCCCVVCCCV', 'CVCCVCCCCVVCVCV'), None),
    'otm2fvtgk3': ('lpuch63qxj', -2, '', (10,), None),
    'czcqrbdo4u': ('r3746j9425', 'base', 'vowel', ('VVCCVCCCVVVC', 'VVVCVCCCVVVC'), None),
    'fnhjt6a1p7': ('xya25im2bk', 3, '', ((15, 12, 16, 9, 14),), ((15, 12, 16, 9, 16),)),
    'vxld3v931o': ('vu91eqvu8f', 40, '', ((41, 37, 39, 41, 43, 45, 42, 40, 44, 45, 41, 36, 39, 43, 35, 41, 36, 44, 41, 42, 46, 43, 39, 42, 41),), None),
    'g5h0k6qvt2': ('n8w65lpwyu', 'neck', '', ('CCVVVCVCVVCCC',), None),
    'p0ydz1w5f2': ('truoxvjkbm', 2, '', ((13, 12, 11, 6, 11),), None),
    'nnxv33dwn9': ('gg8w0fuaxo', 1, '', ((9, 13, 17, 14, 12),), None),
    'qpmkjbobzn': ('cz09kjzvhn', 'shoulder', '', ('VVVVCCVCVVCV',), None),
    'rf52bwr55t': ('ut4zrw8dea', 6, '', ((10, 10, 20, 18, 10),), None),
    'v5p6q1dkwd': ('tv5al5ttqm', 3, '', (11,), None),
    'pujo6sgix5': ('ip751pqgjq', -3, '', (8,), (10,)),
    'py200tt2jz': ('lpmqh8xtcd', 20, '', ((22, 23, 25, 16, 26, 17, 19, 16, 14, 16, 25, 19, 23, 18, 22, 20, 25, 23, 14, 15, 20, 23, 22, 16, 25),), None),
    'd6nea312bc': ('cz09kjzvhn', 'neck', '', ('CCVVVCVCVVCVVV',), None),
    'rk73wvqz5b': ('gg8w0fuaxo', 3, 'daylight', ((19, 12, 7, 15, 15), (6, 5, 17, 15, 18)), None),
    'bt2i0mjbv3': ('ntr4827638', 5, '', ((19, 15, 21, 10, 15),), None),
    'e8fdvsmgz1': ('ntr4827638', 1, '', ((5, 13, 15, 11, 14),), None),
    'guv2q47jox': ('v2rzmuxeuy', 'handle', '', ('VCCVVVCCVCVV',), None),
    'xkhx7q1k8l': ('tv5al5ttqm', 1, 'higher', (8, 12), None),
    'dqts3ijdzk': ('ut4zrw8dea', 4, 'tungsten', ((21, 17, 16, 9, 13), (5, 16, 19, 20, 15)), None),
    'qem140nxdg': ('truoxvjkbm', 1, 'tungsten', ((8, 13, 12, 4, 10), (9, 6, 9, 8, 14)), None),
    'qiw1kmw5ih': ('xya25im2bk', 1, '', ((15, 16, 15, 7, 10),), None),
    's62f0oqk3k': ('c8joijc7kt', 25, '', ((25, 23, 28, 26, 22, 23, 25, 21, 21, 31, 30, 31, 21, 20, 21, 21, 19, 29, 30, 19, 24, 24, 31, 19, 30),), None),
    'sameyyb0z8': ('ygdejxe16v', 30, '', ((33, 29, 25, 31, 32, 34, 29, 36, 28, 29, 24, 27, 30, 25, 24, 24, 27, 34, 35, 31, 29, 36, 34, 31, 29),), None),
    'u65kbatrs4': ('r3746j9425', 'shoulder', '', ('VCVVCVVCVCCCVCV',), ('VCVCCVVCVCCCVCV',)),
    'o6ixkq59mb': ('arnns3ffbh', 'rim', 'vowel', ('CVCCCVVCCCVC', 'CVCVCVVCCCVC'), None),
    'cl8ycilssv': ('r3746j9425', 'belly', 'consonant', ('CCVCVVVVCVVVCCC', 'CCVCVVVVCVVVCVC'), None),
    'dnd1niq99z': ('wedaxd1gg1', -1, '', (13,), None),
    'o7m9jkeixj': ('gg8w0fuaxo', 5, '', ((16, 16, 19, 12, 9),), ((16, 19, 19, 12, 9),)),
    'mw25edseji': ('lpuch63qxj', 1, '', (7,), None),
    'id7ub4ugi8': ('wedaxd1gg1', 3, 'lower', (9, 11), None),
    'k9omj4y0wo': ('fy3i4pqe4m', -1, '', (11,), None),
    'eujykbmabm': ('tv5al5ttqm', 2, '', (11,), None),
    'lpztgnj63z': ('v2rzmuxeuy', 'shoulder', 'consonant', ('CVCVVVVCVVVCCV', 'CVCVVVVVVVVCCV'), None),
    'tzh4gu0jld': ('ygdejxe16v', 20, '', ((22, 14, 26, 16, 20, 20, 23, 19, 17, 26, 26, 17, 18, 14, 21, 20, 17, 18, 22, 24, 20, 17, 18, 21, 14),), None),
    'x4bjyxe94j': ('fy3i4pqe4m', 3, 'higher', (8, 15), None),
    'q885569rb1': ('ip751pqgjq', 1, '', (9,), None),
    'bu9y4ua5k6': ('fy3i4pqe4m', 2, '', (9,), None),
    'vpftlvqvi7': ('lpuch63qxj', 2, '', (7,), (10,)),
    'mkfed6oflq': ('ntr4827638', 2, '', ((11, 17, 9, 9, 12),), None),
    'k8j4uog2j0': ('ip751pqgjq', -1, '', (8,), None),
    'a7rjhctalu': ('gg8w0fuaxo', 4, '', ((9, 19, 17, 16, 17),), None),
    'e42x5kfiw9': ('arnns3ffbh', 'belly', '', ('VCVCVCVVCV',), None),
    'rwf2okx76k': ('lpuch63qxj', 3, 'lower', (9, 13), None),
    'x7atr88mzd': ('xya25im2bk', 6, 'daylight', ((16, 13, 19, 11, 16), (5, 16, 14, 13, 16)), None),
    'xsgiawclax': ('c8joijc7kt', 30, '', ((30, 34, 28, 31, 36, 36, 32, 24, 34, 26, 35, 30, 35, 29, 25, 35, 33, 25, 25, 34, 30, 29, 35, 26, 31),), None),
    'xszlq4hmei': ('lpmqh8xtcd', 45, '', ((41, 42, 48, 42, 44, 41, 42, 46, 51, 45, 48, 48, 44, 47, 39, 47, 42, 48, 47, 43, 46, 50, 46, 46, 47),), None),
    'lnqkxnnrtz': ('n8w65lpwyu', 'handle', 'vowel', ('VCCVVCVCVCC', 'VCCVVVVCVCC'), None),
    'xunl8e1y8w': ('cz09kjzvhn', 'rim', 'vowel', ('VCVVCCVCCV', 'VCVVCCVCVV'), None),
    'tq8rh5gniq': ('ut4zrw8dea', 3, '', ((6, 16, 8, 12, 14),), None),
    'z9hkz7xs2m': ('yftn7i8i11', 40, '', ((44, 35, 43, 39, 36, 45, 39, 41, 36, 34, 44, 40, 41, 34, 43, 39, 44, 36, 39, 36, 36, 41, 43, 46, 46),), None),
    'hzrhnwpd32': ('n8w65lpwyu', 'base', '', ('CVCCCCCVVVVCVC',), None),
    'vh1psevibw': ('xya25im2bk', 2, 'tungsten', ((12, 7, 9, 13, 5), (9, 6, 15, 10, 17)), None),
    'lmeo4vpqz0': ('ip751pqgjq', 3, '', (6,), None),
    'pupst3vr2x': ('r3746j9425', 'rim', '', ('CVCCVVVCCCCCVCV',), None),
    'ato7e6bdc0': ('truoxvjkbm', 5, 'daylight', ((17, 17, 19, 9, 6), (4, 7, 13, 22, 16)), None),
    'ekcnletlr6': ('truoxvjkbm', 4, '', ((18, 18, 11, 11, 11),), None),
    'wna6conau4': ('c8joijc7kt', 20, 'glossy', ((22, 23, 15, 26, 25, 25, 24, 22, 26, 18, 20, 24, 23, 23, 18, 23, 24, 25, 14, 18, 14, 15, 23, 25, 14), (23, 18, 24, 17, 16, 15, 23, 14, 18, 22, 17, 23, 24, 23, 20, 17, 15, 17, 24, 26, 16, 24, 16, 16, 26)), None),
    'q4zfzz1ueh': ('tv5al5ttqm', -1, '', (9,), None),
    'w4ydvuiij2': ('fy3i4pqe4m', -3, '', (14,), None),
    'nraifv306x': ('ygdejxe16v', 35, 'glossy', ((29, 32, 38, 36, 34, 40, 33, 39, 37, 37, 32, 40, 34, 30, 41, 30, 33, 30, 38, 41, 30, 32, 31, 33, 35), (32, 31, 39, 36, 30, 34, 30, 41, 32, 39, 29, 35, 36, 29, 40, 32, 40, 36, 38, 29, 32, 40, 35, 29, 38)), None),
    'z5eknip1om': ('wedaxd1gg1', -3, '', (12,), None),
    'toydks71e7': ('xya25im2bk', 5, '', ((8, 13, 19, 15, 19),), None),
    'iwsqyfach8': ('vu91eqvu8f', 20, '', ((18, 21, 17, 15, 14, 15, 16, 22, 15, 16, 19, 21, 24, 23, 21, 25, 24, 25, 23, 15, 18, 16, 22, 24, 19),), None),
    'p40abq0o8z': ('r3746j9425', 'neck', '', ('VVCCCVCCCCVCC',), None),
    'o0u6xcpk1a': ('ntr4827638', 3, 'tungsten', ((9, 18, 14, 6, 14), (9, 14, 14, 14, 22)), None),
    'r016bx8ld7': ('truoxvjkbm', 3, '', ((7, 12, 10, 10, 7),), None),
    'ofc6oiezv7': ('v2rzmuxeuy', 'rim', '', ('VVCCVVVCCVCCCCV',), None),
    'azre8dxh30': ('fy3i4pqe4m', 1, 'lower', (6, 13), None),
    'bygxi0k1mk': ('arnns3ffbh', 'neck', '', ('CCCVCCVCCVVCV',), None),
    'ibr70ynve8': ('yftn7i8i11', 35, 'matte', ((38, 36, 29, 39, 36, 30, 34, 39, 39, 29, 34, 39, 36, 37, 32, 36, 37, 39, 36, 30, 33, 39, 41, 37, 38), (37, 37, 38, 33, 31, 41, 30, 31, 32, 34, 34, 41, 31, 29, 37, 38, 40, 30, 34, 37, 30, 38, 40, 29, 37)), None),
    'z4jlxr6v1o': ('lpmqh8xtcd', 25, 'glossy', ((19, 22, 29, 29, 31, 19, 19, 31, 27, 31, 24, 23, 31, 31, 19, 26, 26, 24, 29, 28, 20, 21, 25, 22, 23), (19, 24, 19, 20, 30, 26, 24, 25, 21, 23, 31, 19, 20, 22, 24, 30, 22, 25, 22, 22, 29, 24, 21, 30, 23)), None),
    'tf08ns4jy6': ('wedaxd1gg1', -2, 'higher', (7, 11), None),
    'dkmwew5lw7': ('vu91eqvu8f', 35, '', ((39, 34, 38, 37, 30, 32, 31, 35, 38, 29, 30, 32, 32, 37, 38, 30, 30, 34, 40, 37, 33, 37, 35, 32, 32),), ((39, 40, 38, 37, 30, 32, 31, 35, 38, 29, 30, 32, 32, 37, 38, 30, 30, 34, 40, 37, 33, 37, 35, 32, 32),)),
    'x31v8ldaqv': ('vu91eqvu8f', 30, '', ((29, 24, 35, 36, 25, 31, 27, 36, 33, 30, 36, 36, 34, 32, 30, 30, 25, 26, 31, 26, 27, 32, 35, 36, 32),), None),
    'dc1hsiqrn5': ('yftn7i8i11', 20, 'glossy', ((24, 23, 17, 25, 22, 26, 16, 16, 15, 16, 16, 20, 22, 26, 15, 20, 16, 22, 16, 16, 14, 21, 20, 19, 23), (19, 14, 25, 14, 19, 19, 14, 17, 20, 26, 19, 16, 26, 18, 20, 18, 15, 17, 17, 26, 18, 20, 22, 21, 18)), None),
    'f60n6kxspe': ('wedaxd1gg1', 2, '', (10,), None),
    'bydv7iw0rd': ('ygdejxe16v', 45, '', ((51, 48, 51, 45, 51, 47, 39, 42, 39, 46, 41, 41, 42, 43, 39, 49, 45, 46, 50, 44, 44, 45, 44, 43, 51),), None),
    'qsj1gkcxcf': ('lpmqh8xtcd', 30, 'matte', ((26, 26, 30, 29, 30, 28, 27, 33, 35, 32, 28, 29, 26, 30, 28, 33, 33, 34, 31, 24, 36, 29, 33, 24, 31), (30, 31, 34, 29, 27, 28, 31, 30, 25, 30, 30, 36, 32, 29, 28, 34, 27, 29, 35, 31, 34, 36, 27, 25, 26)), None),
}


def _grid(profile, shift, rise, candidate):
    # Lower edge [0, b] at y=0. Upper edge [s, s+t] at y=h.
    _, b, t = profile
    side_steps = gcd(abs(shift), rise) + gcd(abs(shift+t-b), rise)
    border = b + t + side_steps
    inside = (rise*(b+t) - border + 2) // 2
    direction = "left" if shift < 0 else "right"
    delta = abs(shift)
    units = "step" if delta == 1 else "steps"
    label = f"cap starts {delta} {units} {direction} of the foot's left end"
    if candidate != border:
        miss = abs(candidate-border)
        what = "site" if miss == 1 else "sites"
        kind = "short by" if candidate < border else "too large by"
        return None, (f"The {label}. The proposed border tally is {kind} "
                      f"{miss} lattice {what}. No interior tally certified.")
    if (b+shift) % 3 == 0:
        claim = (f"The {label}. There are {inside} lattice sites strictly "
                 f"inside the tile and {border} on its boundary.")
    elif (b+shift) % 3 == 1:
        claim = (f"At a signed offset of {shift:+d} steps (cap left end minus foot "
                 f"left end), the rim contains {border} grid points and the open "
                 f"interior contains {inside}.")
    else:
        claim = (f"When the {label}, the trapezoid has {border} border points "
                 f"including the corners, plus {inside} strictly interior grid points.")
    return claim, f"Height {rise} grid steps. Each corner enters the rim count once."


def _light(profile, slit, powers, candidate):
    # Five incident line powers in mW. Each sheet multiplies a line by n/8.
    outgoing = [Fraction(p) for p in powers]
    for sheet in profile[1:]:
        outgoing = [v*n/8 for v, n in zip(outgoing, sheet)]
    peak = 440 + 50*outgoing.index(max(outgoing))
    total = sum(outgoing)
    if candidate != peak:
        side = "below" if candidate < peak else "above"
        return None, (f"With the {slit} mm entrance slit the proposed peak wavelength "
                      f"is {abs(candidate-peak)} nm {side} the true peak. "
                      "No transmitted total certified.")
    if (slit + len(profile)) % 3 == 0:
        claim = (f"With an entrance width of {slit} mm, the strongest outgoing line "
                 f"is at {peak} nm. Total transmitted power across the lines is {total} mW.")
    elif (slit + len(profile)) % 3 == 1:
        claim = (f"For the independent scan at a {slit} mm slit the five lines together carry {total} mW after "
                 f"filtration. The {peak} nm component carries the most power.")
    else:
        claim = (f"An opening of {slit} mm gives a combined exit power of {total} mW "
                 f"from the five lines. The peak by line power is at {peak} nm.")
    return claim, "Five incident lines from 440 to 640 nm inclusive, spaced by 50 nm."


def _film(profile, grade, heights, candidate):
    # Translations on whole cells only. The frame excludes every internal cell.
    _, rows, columns, frame = profile
    mask = [(i, j) for i in range(rows) for j in range(columns)
            if not frame or i in (0, rows-1) or j in (0, columns-1)]
    windows = [(sum(heights[(r+i)*5 + c+j] for i, j in mask), -(5*r+c))
               for r in range(6-rows) for c in range(6-columns)]
    mass, negative_index = max(windows)
    index = -negative_index
    row, col = divmod(index, 5)
    if candidate != 1+index:
        if 1 <= candidate <= 25:
            r, c = divmod(candidate-1, 5)
            if r <= 5-rows and c <= 5-columns:
                distance = abs(r-row) + abs(c-col)
                unit = "step" if distance == 1 else "steps"
                return None, (f"For the {grade} µm grade the nominated top left corner "
                              f"is {distance} grid {unit} from the winning corner "
                              "(row and column distances added). Peak mean unverified.")
        return None, f"The proposed corner puts the stencil off the {grade} µm coupon."
    mean = Fraction(mass, len(mask))
    if (grade//5+rows) % 3 == 0:
        claim = (f"On the {grade} µm grade, mean coating peaks at {mean} µm over "
                 f"the covered cells. The top left corner is row {row+1}, column {col+1}.")
    elif (grade//5+rows) % 3 == 1:
        claim = (f"The {grade} µm coupon has its thickest average patch, {mean} µm, "
                 f"with the stencil's top left at row {row+1}, column {col+1}.")
    else:
        claim = (f"For nominal thickness {grade} µm the best placement starts at "
                 f"row {row+1}, column {col+1} (top left). It averages {mean} µm.")
    return claim, f"Scanned all {len(windows)} placements on this 5 by 5 coupon without rotation."


def _groups(profile, location, line, candidate):
    # Prefix DP over a binary transcription. Singles are possible at every site.
    patterns = ("C", "V") + profile[1:]
    ways = [1]
    best = [0]
    for end in range(1, len(line)+1):
        starts = [end-len(p) for p in patterns if line[:end].endswith(p)]
        ways.append(sum(ways[j] for j in starts))
        best.append(1 + min(best[j] for j in starts))
    count, minimum = ways[-1], best[-1]
    if candidate != minimum:
        by = abs(candidate-minimum)
        unit = "group" if by == 1 else "groups"
        how = "understates" if candidate < minimum else "overstates"
        return None, (f"On the {location} strip the trial {how} the minimum by {by} "
                      f"{unit}. The total number of complete segmentations remains open.")
    if (len(profile)+len(location)) % 3 == 0:
        claim = (f"The {location} strip has {count} distinct ways to place word "
                 f"boundaries. The shortest full reading uses {minimum} groups in the given sign order.")
    elif (len(profile)+len(location)) % 3 == 1:
        claim = (f"The minimum group count for the {location} inscription is {minimum}. "
                 f"Counting all lengths gives {count} possible segmentations with no overlaps or gaps.")
    else:
        claim = (f"On the {location}, the entire line splits into allowed units in "
                 f"{count} ways. The minimum of {minimum} groups covers every sign exactly once.")
    return claim, f"All {len(line)} signs covered once, including the disputed sign if present."


def verdict(attempt_id, certificate, revised=False):
    """Return a fresh assessment. True uses the amendment if one exists."""
    if type(revised) is not bool:
        raise TypeError("revised must be a bool")
    if type(attempt_id) is not str:
        raise TypeError("expected a string id")
    key, specimen, choice, original, amendment = _INPUTS[attempt_id]
    profile = _PROFILES[key]
    readings = amendment if revised and amendment is not None else original
    if type(certificate) is not int or abs(certificate) > 10**9:
        return {"status": "unresolved", "detail": "Expected a bounded integer certificate."}
    function, condition, alternatives = {
        "lattice": (_grid, "cap ruling", ("lower", "higher")),
        "optics": (_light, "lamp preset", ("daylight", "tungsten")),
        "coating": (_film, "coupon face", ("matte", "glossy")),
        "script": (_groups, "unclear sign", ("consonant", "vowel")),
    }[profile[0]]
    index = alternatives.index(choice) if choice else 0
    claim, detail = function(profile, specimen, readings[index], certificate)
    if claim is None:
        return {"status": "unresolved", "detail": detail}
    result = {"status": "partial", "detail": detail, "verified_claim": claim}
    if choice:
        result.update(status="conditional", assumptions={condition: choice})
    return result

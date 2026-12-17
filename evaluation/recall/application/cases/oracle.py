"""Finite checks for synthetic case material. No file or process dependencies."""
from itertools import product
from math import prod

_PROFILES = {
    'mw': ('Flint warp', ()),
    'mf': ('Flint weft', (('threading', 'weft'), ('side loops', 'both retained'))),
    'ml': ('Verdet loose', ()),
    'mk': ('Verdet pinned', ()),
    'mo': ('Orris', (('heel', 'folded inward'),)),
    'pf': ('Bare Fawn', ()),
    'pc': ('Bare Chalk', ()),
    'pg': ('Glazed Chalk', (('activity', 2), ('surface', 'intact glaze'))),
    'pa': ('Bare Garnet', ()),
    'ph': ('Glazed Fawn', (('activity', 2), ('surface', 'intact glaze'))),
    'er': ('Myrtle roll', ()),
    'el': ('Linen', ()),
    'et': ('Myrtle ticket', (('feed', 'cut tickets'), ('priority override', 'off'))),
    'ec': ('Copper card', (('feeder', 'latched'),)),
    'ep': ('Copper proof', ()),
    'vs': ('Square Larkspur', ()),
    'vn': ('Breakwater notebook', ()),
    'vl': ('Lilting Larkspur', (('red hooks', 'sounded'), ('pickup', 'kept'))),
    'vb': ('Breakwater folio', ()),
    'vd': ('Dapple', (('marginal ties', 'retained'),)),
}

# Each input gives a profile, statistic, control coordinate, forecast, table and optional corrected table.
_INPUTS = {
    'tlgl2wh085z9kq': ('mw', 9, 10, 70, ((1, 7), (2, 8), (3, 5), (4, 4), (5, 3), (6, 5), (7, 2), (9, 2), (10, 4), (11, 3)), None),
    'qmx9qcb0a85u4i': ('mw', 1, 2, 23, ((1, 7), (2, 8), (3, 5), (4, 4), (5, 3), (6, 5), (7, 2), (9, 2), (10, 4), (11, 3)), None),
    'tfrchr14p691hf': ('mw', 3, 4, 39, ((1, 7), (2, 8), (3, 5), (4, 4), (5, 3), (6, 5), (7, 2), (9, 2), (10, 4), (11, 3)), None),
    'abnykmdl17mqor': ('mw', 2, 3, 22, ((1, 7), (2, 8), (3, 5), (4, 4), (5, 3), (6, 5), (7, 2), (9, 2), (10, 4), (11, 3)), None),
    'pg9n3ws006xa65': ('mw', 6, 7, 21, ((1, 7), (2, 8), (3, 5), (4, 4), (5, 3), (6, 5), (7, 2), (9, 2), (10, 4), (11, 3)), None),
    'esyti2rp9jf16x': ('mf', 2, 3, 35, ((1, 11), (2, 9), (3, 8), (4, 3), (5, 2), (6, 3), (7, 4), (9, 6), (10, 2), (11, 3)), None),
    'tnv4log4nsdprs': ('mf', 6, 7, 39, ((1, 11), (2, 9), (3, 8), (4, 3), (5, 2), (6, 3), (7, 4), (9, 6), (10, 2), (11, 3)), None),
    'bkwsajcxpvahno': ('mf', 3, 4, 41, ((1, 11), (2, 9), (3, 8), (4, 3), (5, 2), (6, 3), (7, 4), (9, 6), (10, 2), (11, 3)), None),
    'ydo9nbwabx61j9': ('mf', 1, 2, 29, ((1, 11), (2, 9), (3, 8), (4, 3), (5, 2), (6, 3), (7, 4), (9, 6), (10, 2), (11, 3)), None),
    'nb8kpnssmjtfm6': ('mf', 9, 10, 59, ((1, 11), (2, 9), (3, 8), (4, 3), (5, 2), (6, 3), (7, 4), (9, 6), (10, 2), (11, 3)), None),
    'lemm16z7kn5bkr': ('ml', 4, 5, 13, ((1, 3), (2, 11), (3, 4), (4, 2), (5, 2), (6, 5), (7, 1), (8, 4), (9, 2)), None),
    'sohpn4ifdhdkkx': ('ml', 1, 2, 25, ((1, 3), (2, 11), (3, 4), (4, 2), (5, 2), (6, 5), (7, 1), (8, 4), (9, 2)), None),
    'ukouqt5ycipd95': ('ml', 2, 3, 15, ((1, 3), (2, 11), (3, 4), (4, 2), (5, 2), (6, 5), (7, 1), (8, 4), (9, 2)), None),
    'cmz71ahkcp3lb9': ('ml', 3, 4, 33, ((1, 3), (2, 11), (3, 4), (4, 2), (5, 2), (6, 5), (7, 1), (8, 4), (9, 2)), None),
    'ajxmfxqrfuclu1': ('ml', 6, 7, 10, ((1, 3), (2, 11), (3, 4), (4, 2), (5, 2), (6, 5), (7, 1), (8, 4), (9, 2)), None),
    'cvsd9wmsjpeg4h': ('mk', 12, 13, 44, ((1, 5), (2, 6), (3, 2), (4, 5), (6, 1), (7, 1), (8, 3), (9, 3), (12, 4), (13, 3), (16, 2), (17, 2)), ((1, 5), (2, 6), (3, 2), (4, 5), (6, 2), (7, 2), (8, 3), (9, 3), (12, 4), (13, 2), (16, 2), (17, 2))),
    'h66dthe6st4zbk': ('mk', 2, 3, 11, ((1, 5), (2, 6), (3, 2), (4, 5), (6, 2), (7, 2), (8, 3), (9, 3), (12, 4), (13, 2), (16, 2), (17, 2)), None),
    'ez9agp6vw97i0r': ('mk', 4, 5, 5, ((1, 5), (2, 6), (3, 2), (4, 5), (6, 2), (7, 2), (8, 3), (9, 3), (12, 4), (13, 2), (16, 2), (17, 2)), None),
    'ze0o9fr755m4nc': ('mk', 16, 17, 39, ((1, 5), (2, 6), (3, 2), (4, 5), (6, 2), (7, 2), (8, 3), (9, 3), (12, 4), (13, 2), (16, 2), (17, 2)), None),
    'ibyddjegzvf0e8': ('mk', 8, 9, 38, ((1, 5), (2, 6), (3, 2), (4, 5), (6, 2), (7, 2), (8, 3), (9, 3), (12, 4), (13, 2), (16, 2), (17, 2)), None),
    'z55vrmqp1a5bhu': ('mo', 10, 11, 35, ((1, 13), (2, 3), (3, 4), (4, 5), (5, 7), (6, 3), (7, 3), (8, 4), (9, 3), (10, 2), (11, 2), (20, 2)), ((1, 13), (2, 3), (3, 4), (4, 5), (5, 7), (6, 3), (7, 3), (8, 4), (9, 3), (10, 4), (11, 2), (20, 1))),
    'e0klezezewerxo': ('mo', 5, 6, 49, ((1, 13), (2, 3), (3, 4), (4, 5), (5, 7), (6, 3), (7, 3), (8, 4), (9, 3), (10, 4), (11, 2), (20, 1)), None),
    'ry50weitu7xo83': ('mo', 4, 5, 48, ((1, 13), (2, 3), (3, 4), (4, 5), (5, 7), (6, 3), (7, 3), (8, 4), (9, 3), (10, 4), (11, 2), (20, 1)), None),
    'wgaxn3kx6ffzad': ('mo', 8, 9, 52, ((1, 13), (2, 3), (3, 4), (4, 5), (5, 7), (6, 3), (7, 3), (8, 4), (9, 3), (10, 4), (11, 2), (20, 1)), None),
    'jvs1xef8tzbic1': ('mo', 6, 7, 34, ((1, 13), (2, 3), (3, 4), (4, 5), (5, 7), (6, 3), (7, 3), (8, 4), (9, 3), (10, 4), (11, 2), (20, 1)), None),
    'dcmnfp2xzvr4af': ('pf', 'M', 7, 2, (1, (16, 23, 12, 14, 10, 5, 3, 2, 2)), None),
    'rtaed04wi3eaxp': ('pf', 'Z', 6, 3, (1, (16, 23, 12, 14, 10, 5, 3, 2, 2)), None),
    'ei6mm9ne80clzt': ('pf', 'K', 7, 2, (1, (16, 23, 12, 14, 10, 5, 3, 2, 2)), None),
    'd0f6w5b8kkthiz': ('pf', 'Q', 8, 2, (1, (16, 23, 12, 14, 10, 5, 3, 2, 2)), None),
    'pskzx9hj0w8c68': ('pf', 'E', 8, 2, (1, (16, 23, 12, 14, 10, 5, 3, 2, 2)), None),
    'ki4dvtq7deyred': ('pc', 'K', 7, 5, (1, (13, 17, 11, 19, 9, 6, 5, 3, 2)), None),
    'e0fcv0g6r7rrb9': ('pc', 'M', 7, 3, (1, (13, 17, 11, 19, 9, 6, 5, 3, 2)), None),
    'ngh7vb8slwl9jc': ('pc', 'Z', 6, 5, (1, (13, 17, 11, 19, 9, 6, 5, 3, 2)), None),
    'rf6lzwp21t29o0': ('pc', 'E', 8, 2, (1, (13, 17, 11, 19, 9, 6, 5, 3, 2)), None),
    'ro0kkp3jntw0hz': ('pc', 'Q', 8, 2, (1, (13, 17, 11, 19, 9, 6, 5, 3, 2)), None),
    'pa0ipwu7ydmk84': ('pg', 'E', 8, 1, (2, (75, 109, 52, 20, 10, 8, 3, 4, 1)), None),
    'xmda1isyyf2qw2': ('pg', 'M', 7, 4, (2, (75, 109, 52, 20, 10, 8, 3, 4, 1)), None),
    'l3qrt13g48lhea': ('pg', 'K', 7, 4, (2, (75, 109, 52, 20, 10, 8, 3, 4, 1)), None),
    'vgq6sxp0irpowd': ('pg', 'Q', 8, 1, (2, (75, 109, 52, 20, 10, 8, 3, 4, 1)), None),
    'evn27fq0x16a6o': ('pg', 'Z', 6, 3, (2, (75, 109, 52, 20, 10, 8, 3, 4, 1)), None),
    'jf2gvrligc9uzr': ('pa', 'Z', 6, 2, (1, (18, 19, 17, 11, 6, 7, 2, 3, 1)), (1, (22, 19, 17, 11, 6, 7, 2, 3, 1))),
    'y4bsyexr3ju8s8': ('pa', 'Q', 8, 1, (1, (22, 19, 17, 11, 6, 7, 2, 3, 1)), None),
    'fjouyhh2mbzmcz': ('pa', 'K', 7, 3, (1, (22, 19, 17, 11, 6, 7, 2, 3, 1)), None),
    'xcaez5oi77bmtx': ('pa', 'E', 8, 1, (1, (22, 19, 17, 11, 6, 7, 2, 3, 1)), None),
    'hsfgo9rd0xb8yu': ('pa', 'M', 7, 3, (1, (22, 19, 17, 11, 6, 7, 2, 3, 1)), None),
    'imeqk3p06b46wg': ('ph', 'E', 8, 3, (2, (124, 103, 52, 23, 6, 4, 1, 2, 3)), (2, (124, 103, 52, 23, 6, 4, 1, 2, 1))),
    'xjbhmd3cv59ztq': ('ph', 'M', 7, 2, (2, (124, 103, 52, 23, 6, 4, 1, 2, 1)), None),
    'wj526fz3cjdcsw': ('ph', 'Z', 6, 1, (2, (124, 103, 52, 23, 6, 4, 1, 2, 1)), None),
    'v5q6hv14amctq7': ('ph', 'Q', 8, 1, (2, (124, 103, 52, 23, 6, 4, 1, 2, 1)), None),
    'p2dffsj0gcweg7': ('ph', 'K', 7, 2, (2, (124, 103, 52, 23, 6, 4, 1, 2, 1)), None),
    'k3060l6er4jzde': ('er', 'W', 1, 4, ((0, 4), (1, 2), (4, 1), (9, 2), (12, 4), (14, 3), (15, 2), (19, 4), (26, 5), (27, 2), (29, 3)), None),
    'nv4sdn4kvtti4o': ('er', 'I', 1, 4, ((0, 4), (1, 2), (4, 1), (9, 2), (12, 4), (14, 3), (15, 2), (19, 4), (26, 5), (27, 2), (29, 3)), None),
    'r7g6ctmgmgfq3r': ('er', 'P', 2, 2, ((0, 4), (1, 2), (4, 1), (9, 2), (12, 4), (14, 3), (15, 2), (19, 4), (26, 5), (27, 2), (29, 3)), None),
    'e0clrnm4wp4cnl': ('er', 'N', 5, 4, ((0, 4), (1, 2), (4, 1), (9, 2), (12, 4), (14, 3), (15, 2), (19, 4), (26, 5), (27, 2), (29, 3)), None),
    'qos65ru5hic2dp': ('er', 'T', 3, 1, ((0, 4), (1, 2), (4, 1), (9, 2), (12, 4), (14, 3), (15, 2), (19, 4), (26, 5), (27, 2), (29, 3)), None),
    'lggwkw9nfbzra2': ('el', 'I', 1, 4, ((0, 5), (3, 1), (5, 2), (6, 1), (11, 3), (15, 4), (16, 2), (18, 4), (23, 2), (26, 1), (29, 3), (34, 4), (35, 2)), None),
    'gbx9l7a3z0kivv': ('el', 'W', 1, 5, ((0, 5), (3, 1), (5, 2), (6, 1), (11, 3), (15, 4), (16, 2), (18, 4), (24, 2), (26, 1), (29, 3), (34, 4), (35, 2)), ((0, 5), (3, 1), (5, 2), (6, 1), (11, 3), (15, 4), (16, 2), (18, 4), (23, 2), (26, 1), (29, 3), (34, 4), (35, 2))),
    'grcm6sy44hqrre': ('el', 'T', 3, 2, ((0, 5), (3, 1), (5, 2), (6, 1), (11, 3), (15, 4), (16, 2), (18, 4), (23, 2), (26, 1), (29, 3), (34, 4), (35, 2)), None),
    'uo2y374qp6k0m4': ('el', 'P', 2, 1, ((0, 5), (3, 1), (5, 2), (6, 1), (11, 3), (15, 4), (16, 2), (18, 4), (23, 2), (26, 1), (29, 3), (34, 4), (35, 2)), None),
    'sfj6njtjsakbp1': ('el', 'N', 5, 3, ((0, 5), (3, 1), (5, 2), (6, 1), (11, 3), (15, 4), (16, 2), (18, 4), (23, 2), (26, 1), (29, 3), (34, 4), (35, 2)), None),
    'gaktab47jaeyhr': ('et', 'N', 5, 2, ((0, 2), (1, 4), (3, 2), (4, 3), (10, 2), (14, 1), (17, 4), (20, 3), (25, 3), (28, 1), (30, 5), (31, 3)), None),
    'hrih3g0p3hf80j': ('et', 'T', 3, 2, ((0, 2), (1, 4), (3, 2), (4, 3), (10, 2), (14, 1), (17, 4), (20, 3), (25, 3), (28, 1), (30, 5), (31, 3)), None),
    'ss5wupade3fxof': ('et', 'P', 2, 4, ((0, 2), (1, 4), (3, 2), (4, 3), (10, 2), (14, 1), (17, 4), (20, 3), (25, 3), (28, 1), (30, 5), (31, 3)), None),
    'c8x5jglozsnlea': ('et', 'I', 1, 2, ((0, 2), (1, 4), (3, 2), (4, 3), (10, 2), (14, 1), (17, 4), (20, 3), (25, 3), (28, 1), (30, 5), (31, 3)), None),
    'nl1auja5ckxp3w': ('et', 'W', 1, 2, ((0, 2), (1, 4), (3, 2), (4, 3), (10, 2), (14, 1), (17, 4), (20, 3), (25, 3), (28, 1), (30, 5), (31, 3)), None),
    'cu0gswto83y6fd': ('ec', 'W', 1, 4, ((0, 4), (2, 2), (3, 4), (6, 2), (12, 1), (13, 4), (15, 3), (21, 2), (22, 4), (28, 3)), ((0, 3), (2, 2), (3, 4), (6, 2), (12, 1), (13, 4), (15, 3), (21, 2), (22, 4), (28, 3))),
    'ciqffqixfgvq0m': ('ec', 'N', 5, 1, ((0, 3), (2, 2), (3, 4), (6, 2), (12, 1), (13, 4), (15, 3), (21, 2), (22, 4), (28, 3)), None),
    'o32tbbbtu2oiz4': ('ec', 'I', 1, 3, ((0, 3), (2, 2), (3, 4), (6, 2), (12, 1), (13, 4), (15, 3), (21, 2), (22, 4), (28, 3)), None),
    'cocz8tm79grkch': ('ec', 'T', 3, 4, ((0, 3), (2, 2), (3, 4), (6, 2), (12, 1), (13, 4), (15, 3), (21, 2), (22, 4), (28, 3)), None),
    'bnei614yw92wbo': ('ec', 'P', 2, 2, ((0, 3), (2, 2), (3, 4), (6, 2), (12, 1), (13, 4), (15, 3), (21, 2), (22, 4), (28, 3)), None),
    'q6e6dn9u7yc01m': ('ep', 'P', 2, 1, ((0, 4), (1, 1), (2, 3), (5, 2), (12, 2), (14, 4), (16, 2), (23, 5), (24, 1), (25, 3)), None),
    'znb0oonzmip3t2': ('ep', 'N', 5, 2, ((0, 4), (1, 1), (2, 3), (5, 2), (12, 2), (14, 4), (16, 2), (23, 5), (24, 1), (25, 3)), None),
    'sjhadn4id1laei': ('ep', 'T', 3, 3, ((0, 4), (1, 1), (2, 3), (5, 2), (12, 2), (14, 4), (16, 2), (23, 5), (24, 1), (25, 3)), None),
    'z0uy4h33tetbb6': ('ep', 'I', 1, 4, ((0, 4), (1, 1), (2, 3), (5, 2), (12, 2), (14, 4), (16, 2), (23, 5), (24, 1), (25, 3)), None),
    'udzb1qp9j44aex': ('ep', 'W', 1, 4, ((0, 4), (1, 1), (2, 3), (5, 2), (12, 2), (14, 4), (16, 2), (23, 5), (24, 1), (25, 3)), None),
    'qaxbmrqv3slogc': ('vs', 8, 1, 5, (6, (((2, 1, 2), (2, 1), (1, 2, 1)), ((1, 2), (1, 2, 1)), ((3, 2, 1, 2, 3, 2),))), None),
    'kcwfyjovfq790n': ('vs', 7, 1, 5, (6, (((2, 1, 2), (2, 1), (1, 2, 1)), ((1, 2), (1, 2, 1)), ((3, 2, 1, 2, 3, 2),))), None),
    'vxhr40vcejte7k': ('vs', 9, 1, 5, (6, (((2, 1, 2), (2, 1), (1, 2, 1)), ((1, 2), (1, 2, 1)), ((3, 2, 1, 2, 3, 2),))), None),
    'gnbmgcm93gd3p7': ('vs', 6, 1, 5, (6, (((2, 1, 2), (2, 1), (1, 2, 1)), ((1, 2), (1, 2, 1)), ((3, 2, 1, 2, 3, 2),))), None),
    't9hr7lxeyicj1d': ('vs', 10, 1, 5, (6, (((2, 1, 2), (2, 1), (1, 2, 1)), ((1, 2), (1, 2, 1)), ((3, 2, 1, 2, 3, 2),))), None),
    'k9mq82orxywr39': ('vn', 7, 1, 3, (7, (((1, 2), (2, 2), (2, 2, 1)), ((2, 2), (1, 2, 2)), ((1, 3, 4, 2, 1, 1),))), None),
    'ubhn7tbcks36vp': ('vn', 10, 1, 3, (7, (((1, 2), (2, 2), (2, 2, 1)), ((2, 2), (1, 2, 2)), ((1, 3, 4, 2, 1, 1),))), None),
    'kcmpgpjxa6v7p8': ('vn', 11, 1, 3, (7, (((1, 2), (2, 2), (2, 2, 1)), ((2, 2), (1, 2, 2)), ((1, 3, 4, 2, 1, 1),))), None),
    'ca27xhf5axxqkx': ('vn', 9, 1, 3, (7, (((1, 2), (2, 2), (2, 2, 1)), ((2, 2), (1, 2, 2)), ((1, 3, 4, 2, 1, 1),))), None),
    'tkjufzup9ijsh4': ('vn', 8, 1, 3, (7, (((1, 2), (2, 2), (2, 2, 1)), ((2, 2), (1, 2, 2)), ((1, 3, 4, 2, 1, 1),))), None),
    'tc1tax7mpqvzh7': ('vl', 6, 1, 5, (6, (((1, 3, 1), (3, 2), (1, 1, 2)), ((2, 2), (3, 1, 1)), ((1, 3, 5, 2, 1, 3),))), None),
    'k86aquhvsvhrnw': ('vl', 10, 1, 5, (6, (((1, 3, 1), (3, 2), (1, 1, 2)), ((2, 2), (3, 1, 1)), ((1, 3, 5, 2, 1, 3),))), None),
    'gtuv9hxd9w9pfm': ('vl', 7, 1, 5, (6, (((1, 3, 1), (3, 2), (1, 1, 2)), ((2, 2), (3, 1, 1)), ((1, 3, 5, 2, 1, 3),))), None),
    'kbfmgqfxl81gva': ('vl', 8, 1, 5, (6, (((1, 3, 1), (3, 2), (1, 1, 2)), ((2, 2), (3, 1, 1)), ((1, 3, 5, 2, 1, 3),))), None),
    'ozim7peuee6tjx': ('vl', 9, 1, 5, (6, (((1, 3, 1), (3, 2), (1, 1, 2)), ((2, 2), (3, 1, 1)), ((1, 3, 5, 2, 1, 3),))), None),
    'stiq8y20rwjv6x': ('vb', 11, 1, 4, (7, (((2, 3), (1, 4), (2, 2, 1)), ((1, 2), (2, 2, 3)), ((3, 1, 4, 5, 2, 3),))), None),
    'd2ju5487ppkrzb': ('vb', 9, 1, 5, (7, (((2, 3), (1, 4), (2, 2, 1)), ((1, 2), (2, 2, 3)), ((3, 1, 1, 5, 2, 3),))), (7, (((2, 3), (1, 4), (2, 2, 1)), ((1, 2), (2, 2, 3)), ((3, 1, 4, 5, 2, 3),)))),
    'aap7li6mwrbtp9': ('vb', 8, 1, 5, (7, (((2, 3), (1, 4), (2, 2, 1)), ((1, 2), (2, 2, 3)), ((3, 1, 4, 5, 2, 3),))), None),
    'l0mhfxtpyii7xu': ('vb', 7, 1, 5, (7, (((2, 3), (1, 4), (2, 2, 1)), ((1, 2), (2, 2, 3)), ((3, 1, 4, 5, 2, 3),))), None),
    'ygt6axyy0bthkm': ('vb', 10, 1, 5, (7, (((2, 3), (1, 4), (2, 2, 1)), ((1, 2), (2, 2, 3)), ((3, 1, 4, 5, 2, 3),))), None),
    'afwmtpsomph2gj': ('vd', 10, 1, 5, (8, (((2, 2, 1), (2, 1, 1), (1, 3)), ((1, 1), (3, 1, 2)), ((2, 1, 3, 2, 1, 3),))), (8, (((1, 2, 1), (2, 1, 1), (1, 3)), ((1, 1), (3, 1, 2)), ((2, 1, 3, 2, 1, 3),)))),
    'zudrhlmbaevnhs': ('vd', 8, 1, 4, (8, (((1, 2, 1), (2, 1, 1), (1, 3)), ((1, 1), (3, 1, 2)), ((2, 1, 3, 2, 1, 3),))), None),
    'llf542vimbv3m6': ('vd', 12, 1, 4, (8, (((1, 2, 1), (2, 1, 1), (1, 3)), ((1, 1), (3, 1, 2)), ((2, 1, 3, 2, 1, 3),))), None),
    'n7yc36iqzkndy7': ('vd', 9, 1, 4, (8, (((1, 2, 1), (2, 1, 1), (1, 3)), ((1, 1), (3, 1, 2)), ((2, 1, 3, 2, 1, 3),))), None),
    'w8svd9uazrqzv1': ('vd', 11, 1, 4, (8, (((1, 2, 1), (2, 1, 1), (1, 3)), ((1, 1), (3, 1, 2)), ((2, 1, 3, 2, 1, 3),))), None),
}


_PHYSICAL = {
    "Z": "total statistical weight",
    "M": "first occupancy sum",
    "Q": "second occupancy sum",
    "E": "even-occupancy weight",
    "K": "first occupancy sum restricted to even guest counts",
}
_PRESS = {
    "N": "job census",
    "P": "busy-time calculation",
    "I": "immediate-start census",
    "W": "pre-service wait total",
    "T": "elapsed-time calculation",
}


def _registered(row):
    """A candidate forecasts an audit value for this exact test."""
    profile, target, spot, expected, _, _ = row
    label = _PROFILES[profile][0]
    if profile[0] == "m":
        return f"{label}, turn {target} | return count at {spot} is {expected}"
    if profile[0] == "p":
        return f"{label}, {target} | degeneracy at {spot} is {expected}"
    if profile[0] == "e":
        return f"{label}, {target} | service at job {spot} is {expected}"
    return f"{label}, {target} pulses | lead cell {spot} admits {expected}"


def _permutation(ledger, turns, spot):
    mapping = []
    for length, multiplicity in ledger:
        for _ in range(multiplicity):
            start = len(mapping)
            mapping.extend(range(start + 1, start + length))
            mapping.append(start)

    def fixed(n):
        positions = list(range(len(mapping)))
        for _ in range(n):
            positions = [mapping[pos] for pos in positions]
        return sum(i == pos for i, pos in enumerate(positions))

    return fixed(turns), fixed(spot)


def _tray(data, moment, spot):
    q, multiplicities = data
    total = 0
    for j, g in enumerate(multiplicities):
        factor = {"Z": 1, "M": j, "Q": j*j, "E": int(j % 2 == 0),
                  "K": j if j % 2 == 0 else 0}[moment]
        total += g * q**j * factor
    return total, multiplicities[spot]


def _press(jobs, metric, spot):
    finish = jobs[0][0]
    waits = []
    for release, service in jobs:
        start = max(release, finish)
        waits.append(start - release)
        finish = start + service
    summary = {"T": finish - jobs[0][0], "N": len(jobs), "W": sum(waits),
               "P": sum(service for _, service in jobs), "I": waits.count(0)}
    return summary[metric], jobs[spot - 1][1]


def _music(score, length, spot):
    floor, routes = score
    total = 0
    for route in routes:
        for setting in product(*(enumerate(cell) for cell in route)):
            if floor + sum(extra for extra, _ in setting) == length:
                total += prod(n for _, n in setting)
    return total, sum(routes[0][spot - 1])


def _diagnostic(kind, name, target, spot, expected, seen):
    if kind == "m":
        return (f"{name} failed the check for its turn-{target} census. "
                f"On the adjoining turn {spot}, {seen} marks were home. "
                f"The forecast was {expected}. The turn-{target} count is open.")
    if kind == "p":
        return (f"The check on the {_PHYSICAL[target]} for {name} failed. "
                f"At exactly {spot} guests the unweighted count was {seen}, "
                f"against a prediction of {expected}. The sum under test is unconfirmed.")
    if kind == "e":
        return (f"{name}'s {_PRESS[target]} failed a spot check. "
                f"Job {spot} took {seen} service ticks against a forecast of {expected}. "
                "The proposed aggregate remains open.")
    return (f"{name}'s {target}-pulse count did not pass. "
            f"Cell {spot} of the leading route admits {seen} spellings. "
            f"The candidate allowed {expected}. The duration count is unverified.")


def _finding(kind, name, data, target, n):
    if kind == "m":
        if target == 1:
            claim = f"A single turn of {name} fixes {n} marks."
        elif target in (2, 4, 8, 16):
            claim = f"After {target} turns of {name}, {n} marks are home, including earlier returners."
        elif target in (3, 9):
            claim = f"The {name} permutation to power {target} has {n} fixed marks."
        else:
            claim = f"{name} puts {n} marks over their original sockets on turn {target}."
        return claim, "Each socket was followed through the full sequence of turns."
    if kind == "p":
        claim = {
            "Z": f"{name} has total statistical weight Z = {n}.",
            "M": f"For {name}, summing j times each configuration's weight gives M = {n}.",
            "Q": f"The sum of j squared times configuration weight for {name} is Q = {n}.",
            "E": f"Even guest counts, including zero, contribute weight E = {n} on {name}.",
            "K": f"In {name} the sum of j times weight over only even guest counts is K = {n}.",
        }[target]
        return claim, (f"Here j counts guests. Each admitted configuration was weighted "
                       f"by {data[0]}^j before summation. No division by total weight was made.")
    if kind == "e":
        claim = {
            "N": f"The {name} log contains {n} completed jobs.",
            "I": f"On {name}, {n} jobs started service exactly at release.",
            "T": f"From the first release to the last completion, {name} spans {n} ticks.",
            "P": f"The single press was busy for {n} ticks altogether during {name}.",
            "W": f"{name} accumulated {n} job-ticks of waiting, measured from release to start of service.",
        }[target]
        return claim, "A job finishing at a tick boundary frees the press for the next start at that boundary."
    if target % 3 == 0:
        claim = f"There are {n} distinct realizations of {name} lasting exactly {target} pulses."
    elif target % 3 == 1:
        claim = f"The {target}-pulse entries in {name} comprise {n} different readings."
    else:
        claim = f"At a duration of {target} pulses, {name} permits {n} realizations."
    return claim, "The lengths were summed along each route. Different notated choices remained distinct."


def verdict(attempt_id, certificate, revised=False):
    """Recompute the observable check. Invalid registrations raise ValueError."""
    if type(attempt_id) is not str or attempt_id not in _INPUTS:
        raise ValueError("Unknown test")
    if type(revised) is not bool:
        raise ValueError("Use a Boolean revision selector")
    row = _INPUTS[attempt_id]
    if type(certificate) is not str or certificate != _registered(row):
        raise ValueError("Unregistered certificate")
    profile, target, spot, expected, original, corrected = row
    data = corrected if revised else original
    if data is None:
        raise ValueError("No revision was registered for this test")
    name, assumptions = _PROFILES[profile]
    kind = profile[0]
    evaluate = {"m": _permutation, "p": _tray, "e": _press, "v": _music}[kind]
    value, observed = evaluate(data, target, spot)
    if observed != expected:
        return {"status": "unresolved",
                "detail": _diagnostic(kind, name, target, spot, expected, observed)}
    claim, detail = _finding(kind, name, data, target, value)
    result = {"status": "conditional" if assumptions else "partial",
              "verified_claim": claim, "detail": detail}
    if assumptions:
        result["assumptions"] = dict(assumptions)
    return result

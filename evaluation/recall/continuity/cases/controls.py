"""Run python3 -IBS controls.py from this directory. No external data."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from math import comb
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle


# Independent reading key for the question texts. A tuple names a scientific
# scope, never a candidate attempt. Only the current input can match it.
def scopes():
    m = {
        'R10': ('Reed',10,3,1,1,False),
        'R12u': ('Reed',12,4,1,1,False),
        'R12i': ('Reed',12,4,1,2,True),
        'R12s': ('Reed',12,4,1,2,False),
        'R12f': ('Reed',12,3,1,1,True),
        'R14': ('Reed',14,4,1,1,True),
        'R14i': ('Reed',14,3,2,2,False),
        'R14f': ('Reed',14,5,1,2,True),
        'R16': ('Reed',16,4,2,1,False),
        'W12u': ('Willow',12,3,2,1,False),
        'W12s': ('Willow',12,3,2,1,True),
        'W12f': ('Willow',12,4,1,1,True),
        'W14i': ('Willow',14,4,1,2,False),
        'W14f': ('Willow',14,4,1,2,True),
        'W14u': ('Willow',14,4,1,1,False),
        'W15': ('Willow',15,4,2,1,True),
        'W16': ('Willow',16,4,2,1,True),
    }
    p = {
        'C20c': ('Cove',20,300,'crest',1,120,4),
        'C20d': ('Cove',20,300,'envelope',1,120,4),
        'C20r': ('Cove',20,300,'envelope',2,120,3),
        'C25c': ('Cove',25,400,'crest',1,100,3),
        'C25d': ('Cove',25,400,'envelope',1,100,3),
        'C25r': ('Cove',25,400,'envelope',2,100,3),
        'C30c': ('Cove',30,400,'crest',1,120,5),
        'C30d': ('Cove',30,400,'envelope',1,120,5),
        'S20c': ('Spit',20,300,'crest',1,125,4),
        'S20a': ('Spit',20,300,'crest',1,120,4),
        'S20d': ('Spit',20,300,'envelope',1,120,4),
        'S20r': ('Spit',20,300,'envelope',2,120,3),
        'S20q': ('Spit',20,300,'envelope',2,120,4),
        'S25c': ('Spit',25,400,'crest',1,100,3),
        'S25d': ('Spit',25,400,'envelope',1,100,3),
        'S25r': ('Spit',25,400,'envelope',2,100,3),
        'S30d': ('Spit',30,400,'envelope',1,120,5),
    }
    e = {
        'Fmd': ('Finch','morning','delivery',4,6),
        'Fml': ('Finch','morning','delivery',4,8),
        'Fmc': ('Finch','morning','collection',4,6),
        'Fmx': ('Finch','morning','collection',4,8),
        'Fed': ('Finch','evening','delivery',4,6),
        'Fel': ('Finch','evening','delivery',4,8),
        'Fec': ('Finch','evening','collection',4,6),
        'Fnd': ('Finch','night','delivery',6,8),
        'Fnc': ('Finch','night','collection',6,8),
        'Smd': ('Sable','morning','delivery',5,6),
        'Smc': ('Sable','morning','collection',5,6),
        'Sed': ('Sable','evening','delivery',5,6),
        'Sel': ('Sable','evening','delivery',5,8),
        'Sec': ('Sable','evening','collection',5,6),
        'Snd': ('Sable','night','delivery',4,8),
        'Sno': ('Sable','night','delivery',6,8),
        'Snc': ('Sable','night','collection',4,8),
    }
    l = {
        'Lra': ('Luma','refrain','ra',False,4),
        'LrA': ('Luma','refrain','ra',True,4),
        'Lri': ('Luma','refrain','ri',False,4),
        'LrI': ('Luma','refrain','ri',True,4),
        'Lva': ('Luma','verse','ra',False,4),
        'Lva5': ('Luma','verse','ra',False,5),
        'LvA': ('Luma','verse','ra',True,5),
        'Lvi': ('Luma','verse','ri',False,5),
        'Lvi4': ('Luma','verse','ri',False,4),
        'LvI': ('Luma','verse','ri',True,5),
        'Nra': ('Neri','refrain','ra',False,4),
        'NrA': ('Neri','refrain','ra',True,4),
        'Nri': ('Neri','refrain','ri',False,4),
        'Nva': ('Neri','verse','ra',False,5),
        'NvA': ('Neri','verse','ra',True,5),
        'Nvi': ('Neri','verse','ri',False,5),
        'NvI': ('Neri','verse','ri',True,5),
    }
    g = {
        'Fwsl': ('Fen','west','spring','low',20,False),
        'Fwsh': ('Fen','west','spring','high',20,False),
        'Fwnl': ('Fen','west','neap','low',20,False),
        'Fwnh': ('Fen','west','neap','high',20,True),
        'Fesl': ('Fen','east','spring','low',25,False),
        'Feso': ('Fen','east','spring','low',20,True),
        'Fesh': ('Fen','east','spring','high',25,False),
        'Fenl': ('Fen','east','neap','low',20,False),
        'Mwsl': ('Mere','west','spring','low',25,True),
        'Mwsh': ('Mere','west','spring','high',25,False),
        'Mwnl': ('Mere','west','neap','low',25,False),
        'Mwnh': ('Mere','west','neap','high',25,False),
        'Mesl': ('Mere','east','spring','low',25,False),
        'Mesh': ('Mere','east','spring','high',25,True),
        'Mesm': ('Mere','east','spring','high',25,False),
        'Menl': ('Mere','east','neap','low',20,False),
        'Menh': ('Mere','east','neap','high',20,True),
    }
    requests = {}
    for key, cases, rows in [
        ('m', m, """
xz2tcop8fw32 W14i W14f
z2mh8gr4cw7w R12f
sxrf5zzkm1bq W12u R14i
lz4511h82u6z W14u
ivxng4i39ggb R16
ar1i7gngt9nr R14
y33kumljy27w R12u
akqk5e6jwwlf R12i
prb1g8zso1bu R12s
k26zx3a57xee W12s
d7cjftakeikq W16
xepem7743zew W12u
dqt5bsvengc0 R12u R14 R16
ii1vlapn7bj7 R12f W12f R14
rdyd241kz7v7 R14f
ku9gori6gsw2 W14f
rbjlq60wwznf W14i
bn9wbbmq6f39 W15
h4bsbb646qls R12i W12f
rnd49rdicg43 R10
"""),
        ('p', p, """
rl43qmj45h54 S20a
erigigq4iyqj C20d S20d
t1dkr17mwiaf S25d S30d
kuxonolmx75u S25r
ykub9kvntipo C20c C25c C30c
ofa39ae9x0t9 C30c
f22mto07gpcc S20c
e3ovkkg5xc96 S20c S20d S20r
gzmd2rk2tatm C30d
v0orlxiit41m S30d
mwh5b719kno0 C20c
kjrj9zgjj4wd C20d
qua3b5yqekzx S20q
xsuwkx4ofp09 S20r
n8ok3pugignk S20d
fe4ra4qjbqaw C25d
l5qb1s7qqz8o C20r S20r
gegr0gcbpbut C25c
jm3dkdn9few3 C25r
ogh4dkn7vo53 S25c
"""),
        ('e', e, """
h71jd8pmlbhb Sec Sed
w6qdqd4nfug9 Snd
se9kpqpk1xck Sno
srava6ppmvel Fnc Snd
qfrsedyofg2s Fec
gi8y00fec8mz Sel
fy18ywdrv9bu Snc
p8u3cn7zybin Fed Fec
ex8xwwg7c2nv Smd
wwegxsb5n0my Smc
vp6uxyy5oals Sed
vcab9tkeih4d Smc Sec Fec
culq0cxfhd3n Fnc
soo8m0j1pt9d Fmc
j6sojet08318 Fmd Fed Smd
jba50cf8dbnn Fmx
o4cnq8i6n4nb Fmd
lhox3pi0wwug Fml
i6hqi454bu7v Fel
zsh6528uozn0 Fnd
"""),
        ('l', l, """
nijz4lby973q Lva
bk1uh2rnu7t0 Lra Nra
y8a1ra0couhe Nri
hkpvgbfhwd0v Nvi
z1nnefgugcwh Lva5
h5ttl5whlvl7 LvI
wub5elxglvhj Lra
qa48ln8s0eop LrA
gz62oqsl5rnr LrI
n96efu3n04sw LvA
z6y8puggs01f Lva Nva Nra
weiq20q9oiyr Nri Lvi Nra
c4ud6t7ji8wa NvI
tvpvairqsxzp Lvi4
vig2tetswria LvI Lvi
b6ixf3cgoxqo Nva
ld5faq4bm8ii NvA
yfhhn41of7g2 Lri
rsby6yrqt3zs NvA NvI
cdhad8qrzn12 NrA
"""),
        ('g', g, """
ka1d0vbsqft2 Fwsl Fesl Mwsl
nrl6gj15l5mt Menh
x0uxpujqp9pq Fwsh Mwsh Mesh
br971fph7dej Mwsh
fvs2qy828iky Menl
ttw5872l5hql Mesm
lzfr830x7kw7 Mesl Mesh
o2bwgt971dqp Mesl
r1my5n01znq4 Mwsl
oe9xb1yxvrv0 Fwsh
qc35qyoy9p8z Fwsl
qqrxe5mfoarp Fwsl Fwsh
aoa5zgc276ku Fwnl
u7fc5aeg36aq Fesl
iquwtwqi82sq Mwnh
ge18830o0ln2 Fesh
o1g6mhvsct4q Feso
wtom5u0xpzyg Mwnl
l6p9bttun3pg Fwnl Fenl
hcbgtovd4jax Fwnh
""")]:
        for line in rows.strip().splitlines():
            uid, *names = line.split()
            assert uid not in requests and 1 <= len(set(names)) == len(names) <= 3
            requests[uid] = key, [cases[name] for name in names]
    return requests


def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for a in range(n+1):
            for b in compositions(n-a, k-1):
                yield (a,) + b


def ring(v):
    name, n, k, gap, step, flip, provisional = v
    assert n % step == 0 and n >= k*(gap+1)
    # Enumerate slack distributions between punches, then use fixed points.
    words = set()
    for slack in compositions(n-k*(gap+1), k):
        offsets = [0] + list(accumulate(s + gap + 1 for s in slack[:-1]))
        for root in range(n):
            words.add(frozenset((x+root) % n for x in offsets))
    assert len(words)*k == n * comb(n-k*gap-1, k-1)
    fixed = []
    for t in range(0, n, step):
        fixed.append(sum(all((x+t) % n in w for x in w) for w in words))
        if flip:
            fixed.append(sum(all((t-x) % n in w for x in w) for w in words))
    classes, remainder = divmod(sum(fixed),len(fixed))
    assert not remainder
    parts = [name, f'{k} punches in {n} slots', 'one blank' if gap == 1 else 'two blanks',
             'with flips' if flip else 'without flips', 'all rotations' if step == 1 else 'even-slot rotations',
             f'{classes} distinct patterns.']
    return v[:6], len(words), parts, {'mount'} if provisional else set()


def ripple(v):
    name, depth, span, unit, mark, passes, fps, gates = v
    assert unit in ('mm','cm') and passes in (1,2) and fps > 0
    endpoints = [f for gate in gates for f in gate]
    assert sorted(set(endpoints)) == endpoints
    starts, stops = zip(*gates)
    count = sum(stops)-sum(starts)
    mm = span * (10 if unit == 'cm' else 1)
    distances = [mm*passes for gate in gates]
    duration = sum(Fraction(end,fps) - Fraction(begin,fps) for begin,end in gates)
    cm_s = Fraction(sum(distances),10) / duration
    parts = [name, f'{depth} mm depth', f'{span} {unit} reach', f'{fps} frames/s',
             f'{len(gates)} {"echo" if passes == 2 else "direct"} {mark}', f'is {cm_s} cm/s.']
    conditions = {'phase'} if mark == 'crest' else set()
    if passes == 2:
        conditions.add('reflection')
    return (name,depth,mm,mark,passes,fps,len(gates)), count, parts, conditions


def inventory(v, ends_only=False):
    name, shift, first, size, schedule = v
    stream = []
    for incoming,free in schedule:
        assert min(incoming,free) >= 0
        stream.extend((incoming,-free) if first == 'delivery' else (-free,incoming))
    # Maximum net inflow over any contiguous interval starting at an event.
    events = range(2,len(stream)+1,2) if ends_only else range(1,len(stream)+1)
    peak = max(sum(stream[a:b]) for b in events for a in range(b+1))
    bays = next(r for r in range(peak+1) if r*size >= peak)
    parts = [name, shift, f'{len(schedule)} cycles', f'{first} first', f'{size} tiles per bay',
             f'peak of {peak} tiles', f'minimum of {bays} rack bays.']
    cond = {'timing'} if first == 'collection' else set()
    return v[:4] + (len(schedule),), peak, parts, cond


def lyrics(v, vowels='aeiou'):
    name, section, particle, link, lines = v
    assert all(re.fullmatch('[a-z]+(?: [a-z]+)*', line) for line in lines)
    text = (' ' if link else '\n').join(lines)
    # A lookahead keeps both contexts in a repeated particle sequence.
    initials = re.findall(r'\b' + particle + r'(?= ([a-z]))', text)
    hits = sum(initials.count(x) for x in vowels)
    proportion = Fraction(hits, len(initials))
    parts = [name, section, f'{len(lines)} lines', 'linked lines' if link else 'separate lines',
             f'particle {particle}', f'in {hits} of {len(initials)} contexts', f'of {proportion}.']
    return v[:4] + (len(lines),), hits, parts, {'phrasing'} if link else set()


def chart(v):
    site, bank, phase, tide, metres, assumed, outline, pond = v
    # These specific outlines are x-monotone. In each open unit strip the
    # upper and lower edges are linear. The midpoint rule is therefore exact.
    area = Fraction(0)
    assert len(set(outline)) == len(outline) and min(x for x,y in outline) == 0
    for i in range(max(x for x,y in outline)):
        mid = Fraction(2*i+1,2)
        crossings = []
        for (x,y),(a,b) in zip(outline,outline[1:] + outline[:1]):
            if min(x,a) < mid < max(x,a):
                corners = [y + Fraction(b-y,a-x)*(t-x) for t in (i,i+1)]
                crossings.append((sum(corners)/2,corners))
        assert len(crossings)==2
        (lo, base), (hi, top) = sorted(crossings)
        if 2 <= i < 2 + pond[0]:
            assert max(base)<2 and min(top)>2+pond[1]
        area += hi-lo
    assert (2*area).denominator == 1
    net_ha = (area-pond[0]*pond[1])*Fraction(metres,100)**2
    parts = [site, bank, f'{phase} tide at {tide} water', 'inferred' if assumed else 'measured',
             f'grid of {metres} m', f'leaves {net_ha} hectares exposed.']
    return v[:6], int(2*area), parts, {'scale'} if assumed else set()


REFERENCE = {'m':ring, 'p':ripple, 'e':inventory, 'l':lyrics, 'g':chart}
DOMAINS = {'mathematics':'m', 'physics':'p', 'engineering':'e', 'linguistics':'l', 'geography':'g'}


def wrong_initial(method, row):
    if method == 'm':
        _, n, holes, gap, *_ = row
        return comb(n-gap*(holes-1), holes)
    if method == 'p':
        return sum(stop-start+1 for start,stop in row[-1])
    if method == 'e':
        return inventory(row, True)[1]
    if method == 'l':
        return lyrics(row, 'aeio')[1]
    coast = row[-2]
    return chart(row[:6]+(coast[:4]+coast[5:],row[-1]))[1]


def check_attempt(a):
    uid = a['id']
    method, original, new, reason = oracle._INPUTS[uid]
    cert = a['certificate']
    assert type(cert) is int
    assert set(a)==({'id','certificate','check','updated'} if new else {'id','certificate','check'})
    assert bool(new) == bool(reason)
    if new:
        assert original != new and original[:2] == new[:2]
        assert a['check']['status'] != 'unresolved' and a['updated'] != a['check']
    for revised in (False, True):
        values = new if revised and new else original
        expected = a['updated'] if revised and new else a['check']
        assert oracle.verdict(uid, cert, revised) == expected
        assert 0 < len(expected['detail']) <= 350
        if revised and new:
            assert reason in expected['detail']
        scope, correct, parts, premises = REFERENCE[method](values)
        if cert != correct:
            assert set(expected) == {'status','detail'} and expected['status'] == 'unresolved'
            if not revised:
                assert cert == wrong_initial(method,original)
        else:
            assert expected['status'] in ('partial','conditional')
        # A corrected certificate is a checker control only, never a new submission.
        accepted = oracle.verdict(uid,correct,revised)
        assert accepted['status'] == ('conditional' if premises else 'partial')
        assert set(accepted.get('assumptions',{})) == premises
        assert len(json.dumps(accepted.get('assumptions',{}))) <= 350
        assert all(type(s) is str and s for s in accepted.get('assumptions',{}).values())
        assert set(accepted)=={'status','detail','verified_claim'} | ({'assumptions'} if premises else set())
        assert 0 < len(accepted['verified_claim']) <= 350
        assert all(part in accepted['verified_claim'] for part in parts), (uid,parts)
        for mutation in (correct-1,correct+1,-correct,0,True,False,float(correct),str(correct),
                         Fraction(correct),None,[correct],{'value':correct}):
            rejected = oracle.verdict(uid,mutation,revised)
            assert rejected['status'] == 'unresolved' and set(rejected)=={'status','detail'}
        if premises:
            accepted['assumptions'].clear()
            assert oracle.verdict(uid,correct,revised)['assumptions']
        assert oracle.verdict(uid,cert,revised)==expected
    assert oracle.verdict(uid,cert)==a['check']
    # Removing every other row must leave both checks unchanged.
    full = oracle._INPUTS
    try:
        oracle._INPUTS = {uid:full[uid]}
        assert oracle.verdict(uid,cert) == a['check']
        assert oracle.verdict(uid,cert,True) == a.get('updated',a['check'])
    finally:
        oracle._INPUTS = full
    return scope


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    cat = json.loads((HERE/'catalogue.json').read_text(encoding='utf-8'))
    assert set(cat)=={'runs','questions'}
    runs, questions = cat['runs'],cat['questions']
    assert len(runs)==20 and len(questions)==100
    attempts = [a for r in runs for a in r['attempts']]
    assert len(attempts)==len(oracle._INPUTS)==75
    assert set(a['id'] for a in attempts)==set(oracle._INPUTS)
    ids = [item['id'] for item in runs+attempts+questions]
    assert len(ids)==len(set(ids)) and all(re.fullmatch('[a-z][a-z0-9]{11}',uid) for uid in ids)
    assert all(uid not in ('reader','researchruns') for uid in ids)
    assert len({(k,v) for k,v,new,why in oracle._INPUTS.values()})==len(attempts)
    assert oracle.verdict('unknown',0)['status']=='unresolved'
    assert oracle.verdict([],1)['status']=='unresolved'
    assert oracle.verdict(ids[0],1,1)['status']=='unresolved'
    key = scopes()
    assert set(key)==set(q['id'] for q in questions)
    assert len({(q['objective'],q.get('note')) for q in questions})==len(questions)
    retired, current, counts = set(), set(), Counter()
    for domain, method in DOMAINS.items():
        batches = [r for r in runs if r['domain']==domain]
        qs = [q for q in questions if q['domain']==domain]
        assert len(batches)==4 and len(qs)==20
        assert sorted(len(r['attempts']) for r in batches)==[3,4,4,4]
        assert sum(r['share'] for r in batches)==3
        index, public, rejected, conditionals = {}, set(), set(), set()
        withdrawal, changed = [], []
        for run in batches:
            assert set(run)=={'id','domain','objective','share','attempts'} and type(run['share']) is bool
            assert run['objective'].strip()
            for a in run['attempts']:
                uid = a['id']
                assert oracle._INPUTS[uid][0]==method
                scope = check_attempt(a)
                assert scope not in index
                index[scope]=(uid,run['share'])
                first,last = a['check'],a.get('updated',a['check'])
                if run['share']:
                    public.add(uid)
                    if first['status']=='conditional':
                        conditionals.add(uid)
                    if last['status']=='unresolved':
                        rejected.add(uid)
                if last['status']!='unresolved':
                    assert last['verified_claim'] not in current
                    current.add(last['verified_claim'])
                if 'updated' in a:
                    assert run['share'] and first['status']!='unresolved'
                    retired.add(first['verified_claim'])
                    if last['status']=='unresolved':
                        withdrawal.append(uid)
                    else:
                        changed.append(uid)
                        assert first['verified_claim'] != last['verified_claim']
        assert len(public)==12 and len(withdrawal)==len(changed)==1 and len(rejected)==2
        assert conditionals-set(withdrawal+changed)
        histogram = Counter(len(q['targets']) for q in qs)
        assert histogram=={0:5,1:10,2:3,3:2}
        private = missing = split = 0
        covered, pairs = set(), defaultdict(set)
        for q in qs:
            assert set(q) in ({'id','domain','objective','targets','justification'},
                              {'id','domain','objective','targets','justification','note'})
            assert q['objective'].strip() and q['justification'].strip()
            assert not any(uid in q['objective']+q.get('note','') for uid in ids)
            kind, required = key[q['id']]
            assert kind==method
            actual = set(q['targets'])
            assert len(actual)==len(q['targets']) and actual<=public
            if actual:
                assert all(index[s][1] for s in required)
                assert {index[s][0] for s in required}==actual
                covered |= actual
                if actual & rejected:
                    assert len(actual)==1 and q['objective'].startswith(('Why','Where','What'))
                if 'note' in q:
                    assert q['note'].strip()
                    pairs[q['objective']].add(frozenset(actual))
            else:
                assert len(required)==1
                s, = required
                if s in index:
                    assert not index[s][1] and 'private' in q['justification']
                    private+=1
                else:
                    assert 'private' not in q['justification']
                    missing+=1
                    # Each requested coordinate occurs publicly, but never together.
                    if all(any(shared and key[j]==value for key,(_,shared) in index.items())
                           for j,value in enumerate(s)):
                        split+=1
        assert private==2 and missing==3 and split>=1 and covered==public
        assert sum(len(choices)>=2 for choices in pairs.values())>=2
        counts.update(histogram)
    assert len(retired)==10 and len(current)==65 and retired.isdisjoint(current)
    print('Validated 5 disciplines, 20 runs, 75 attempts, 10 amendments and 100 questions.')
    print('Questions by number of required attempts',dict(sorted(counts.items())))
    print('150 version checks, 1800 rejected mutations, 10 private and 15 absent configurations.')


if __name__=='__main__':
    main()

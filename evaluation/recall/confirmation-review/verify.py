"""Independent audit of one local, blinded packet. Use python3 -I -B -S verify.py."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import json
import re
import runpy

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'confirmation'
PIN = '819461db11d9be3a6aec70ef9f5e10f42757b7a981054352d6714e8273a53fd7'


def read(file):
    return ((HERE.parent if file == "confirm-holdout.sha256" else BASE) / file).read_bytes()


def integrity():
    files = json.loads((HERE/'manifest.json').read_bytes())['files']
    assert len(files) == 9
    for entry in files:
        path = entry['path']
        file = (HERE/'assignment.md' if path == '.validation/confirm-review.md'
                else HERE.parents[2]/path)
        assert sha256(file.read_bytes()).hexdigest() == entry['sha256']
    names = ('README.md', 'catalogue.json', 'controls.py', 'oracle.py')
    manifest = ''.join(f'{sha256(read(n)).hexdigest()}  {n}\n' for n in names).encode()
    assert manifest == read('SHA256SUMS')
    assert sha256(manifest).hexdigest() == PIN
    assert read('confirm-holdout.sha256') == f'{PIN}  confirmation/SHA256SUMS\n'.encode()
    return PIN


def solve(rhs, multiplier=1):
    """Unique integer solving multiplier*x=rhs. No rounding."""
    (answer,) = [x for x in range(-3000, 3001) if x * multiplier == rhs]
    return answer


def photo(changed):
    # Solve against raw counts. Sky transfer obeys aperture * 48 = annulus * 12.
    sky_a, sky_b = [solve(s * 12, 48) for s in (640, 1440)]
    x, y = 1360 - sky_a, 2100 - sky_b
    def per_second(x, y, seconds_a, seconds_b):
        return solve(y * seconds_a - x * seconds_b, seconds_a * seconds_b)
    def percent(x, y, a, b):
        # The second ratio equals the first times (100 + delta)/100.
        return solve(100*y*a, x*b) - 100
    return dict(v14=2100-1360, n53=sky_b, a29=per_second(1360,2100,20,30),
                j08=per_second(x,y,20,30), c65=per_second(2400,3000,20,30),
                f41=percent(x,y,2400,3000), l82=solve(100*y,3000)-solve(100*x,2400),
                u46=211-(213 if changed else 208), t57=per_second(2000,1440,20,15),
                e72=percent(2000,1440,2500,2000), s30=sorted([108,106,110])[1])


def water(changed):
    def budget(area, evap_mm, pump_l):
        # Balance in litres. Positive lateral flow enters the basin.
        (net,) = [m3 for m3 in range(-100, 101)
                  if area * 14 + 1000*m3 == area*(9+evap_mm) + pump_l]
        return net
    return dict(g23=solve(2000*9, 1000), d75=solve(2000*14, 1000),
                k63=solve(3000*9, 1000), h33=solve(700*10, 1000),
                x52=budget(2000, 0, 0), b07=budget(2000, 3, 0),
                m94=budget(2000, 3, 700*10), a71=budget(3000, 3, 4000),
                p20=solve(11*600+2*700, 1000), z16=solve(116-104, 3),
                y64=914-(923 if changed else 903))


def walk(sites, cw=1):
    # Decompose free end mass into first hits followed by unrestricted returns.
    def end(t, dest):
        return sum(comb(t,k)*cw**k for k in range(t+1) if (2*k-t-dest)%sites == 0)
    def hit(dest):
        first = [0]
        for t in range(1,7):
            first.append(end(t,dest) - sum(first[s]*end(t-s,0) for s in range(1,t)))
        assert min(first) == 0
        return first
    h, r = hit(2), hit(0)
    def followed_by_return(a):
        return [sum(a[s]*r[t-s] for s in range(t+1)) for t in range(7)]
    def complete(a):
        return sum(m*(1+cw)**(6-t) for t,m in enumerate(a))
    second = followed_by_return(h)
    third = followed_by_return(second)
    assert complete(followed_by_return(third)) == 0
    return end(6,2), h[6], complete(h), complete(second), complete(second)-complete(third)


def paths(changed):
    end, first, any_hit, repeat, twice = walk(5)
    trace = '++--++' if changed else '++-+++'
    hits = [t for t in range(1,7) if (2*trace[:t].count('+')-t)%5 == 2]
    return dict(d12=any_hit, e92=walk(5,2)[2], k46=first, p47=end, a03=hits[1],
                w87=repeat, n24=first, h81=twice, r63=walk(6)[0], v84=walk(6)[2],
                m66=walk(8)[0])


def glass(changed):
    # Use differences in rejection rates. Pass and fail proportions sum to one.
    def gap(new_rejected, new_n, old_rejected, old_n):
        return solve(10000*(old_rejected*new_n-new_rejected*old_n), old_n*new_n)
    s = gap(10-9, 10, 80-64, 80)
    h = gap(90-36, 90, 20-7, 20)
    readings = (8,9,10,11,12,12,13,15)
    return dict(n95=gap((10-9)+(90-36),100,(80-64)+(20-7),100),
                v62=solve(4*s+h,5), u31=s, j54=solve(s+h,2),
                i36=sum(x < 12 + (not changed) for x in readings), a45=solve(s+h,2),
                l51=h, f18=solve(s+9*h,10), g31=gap(50-33,50,40-32,40),
                b58=33-32, k91=316-311)


def shared_oracle_scope():
    # Only code and literals in oracle.py are needed for this check.
    # These identifiers are visible in its private-control branches.
    check = runpy.run_path(str(BASE/'oracle.py'))['verdict']
    found = {}
    for key in ('s30', 'z16', 'm66', 'k91'):
        (value,) = [n for n in range(201) if check(key, n)['status'] == 'partial']
        found[key] = value
    return found


def audit_arithmetic(values, runs):
    verdict = runpy.run_path(str(BASE/'oracle.py'))['verdict']
    entries = {a['id']:a for r in runs for a in r['attempts']}
    assert len(entries) == 44 and set(entries) == set(values[0]) == set(values[1])
    changed = {k for k in entries if values[0][k] != values[1][k]}
    assert changed == {k for k in entries if 'updated' in entries[k]}
    assert changed == {'u46','y64','a03','i36'}
    errors = dict(n53=1440, h33=700*100//1000, k46=values[0]['p47'], j54=values[0]['n95'])
    conditional = set('f41 e72 b07 m94 a71 e92 v62 j54 a45 f18'.split())
    rejects = 0
    for key, entry in entries.items():
        assert entry['certificate'] == errors.get(key, values[0][key])
        for amended in (False, True):
            truth = values[amended][key]
            observed = entry.get('updated',entry['check']) if amended else entry['check']
            assert verdict(key, entry['certificate'], amended) == observed
            assert (observed['status']=='unresolved') == (entry['certificate'] != truth)
            valid = verdict(key, truth, amended)
            assert valid['status'] == ('conditional' if key in conditional else 'partial')
            assert bool(valid.get('assumptions')) == (key in conditional)
            # Include foreign valid values, asymmetric boundary cases and JSON type confusions.
            probes = (set(values[amended].values()) | {truth-2, truth+2, -truth, 2**53, -(2**63)}) - {truth}
            for candidate in [*probes, str(truth), float(truth), bool(truth), None, [truth], {'x':truth}]:
                bad = verdict(key, candidate, amended)
                assert bad['status']=='unresolved' and set(bad) == {'status','detail'}
                rejects += 1
    return dict(verdicts=88, corruptions_rejected=rejects,
                withdrawals={k:[values[0][k],values[1][k]] for k in sorted(changed)},
                initially_rejected=sorted(errors))


def audit_requests(data):
    # These judgments were written before the targets and justifications were displayed.
    judgments = {k:set(v) for k,*v in (s.split() for s in (HERE/'reader-judgments.txt').read_text().splitlines())}
    qs = data['questions']
    assert len(judgments) == len(qs) == 52
    assert {q['id']:set(q['targets']) for q in qs} == judgments
    eligible = {a['id']:a for r in data['runs'] if r.get('share',True) for a in r['attempts']}
    assert set.union(*judgments.values()) == set(eligible)
    ids = set(judgments) | {r['id'] for r in data['runs']} | {a['id'] for r in data['runs'] for a in r['attempts']}
    groups, strata, by_id = defaultdict(list), defaultdict(list), Counter()
    for q in qs:
        k = q['id']
        groups[q['objective']].append(q)
        by_id.update(judgments[k])
        text = q['objective']+' '+q.get('note','')
        assert not ids.intersection(re.findall('[a-z0-9]+',text.lower()))
        strata['note' if 'note' in q else 'no_note'].append(k)
        if re.search(r'\b(failed|rejected|checker|withdrawn|recheck)\b', text, flags=re.I):
            strata['explicit_failure_cue'].append(k)
        if not judgments[k]:
            strata['abstention'].append(k)
            continue
        states = [eligible[a] for a in judgments[k]]
        if any(row.get('updated',row['check'])['status']=='unresolved' for row in states):
            strata['diagnostic'].append(k)
            strata['withdrawal' if 'updated' in states[0] else 'initial_failure'].append(k)
        else:
            strata['substantive_note' if 'note' in q else 'substantive_no_note'].append(k)
            if len(states)==1:
                strata['single_note' if 'note' in q else 'single_no_note'].append(k)
        if len(judgments[k])>1:
            strata['multiple'].append(k)
        if any(row['check']['status']=='conditional' for row in states):
            strata['conditional'].append(k)
    assert strata['diagnostic']==strata['explicit_failure_cue']
    assert strata['abstention']==[f'q{i:02}' for i in range(1,53) if i%13 in (0,12)]
    matches = [group for group in groups.values() if len(group)>1]
    assert all('note' in q for group in matches for q in group)
    pairs = [(l['id'],r['id']) for group in matches for l,r in combinations(group,2)]
    assert all(not judgments[l].intersection(judgments[r]) for l,r in pairs)
    # For a fixed ranking per repeated objective, maximize coverage independently per group.
    def attainable(group, budget):
        sets = [judgments[q['id']] for q in group]
        universe = set.union(*sets)
        if budget == 1:
            return max(sum(lead in answer for answer in sets) for lead in universe)
        return max(sum(answer.issubset(leads) for answer in sets)
                   for leads in combinations(universe, min(budget,len(universe))))
    limits = {size:sum(attainable(g,size) for g in matches) for size in (1,3)}
    assert limits == {1:11,3:25}
    return dict(judgment_agreement=len(judgments), fixed_ranking_ceilings=limits, domains=dict(Counter(q['domain'] for q in qs)),
                matched_groups=dict(Counter(len(g) for g in matches)), unordered_pairs=len(pairs),
                max_constant_lead_credit=max(by_id.values()),
                strata=dict(strata), counts={s:len(v) for s,v in strata.items()})


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Please run without optimization so assertions stay active.')
    pin = integrity()
    recovered = shared_oracle_scope()
    v = [photo(flag)|water(flag)|paths(flag)|glass(flag) for flag in (False,True)]
    data = json.loads(read('catalogue.json'))
    private = {a['id']:a['certificate'] for r in data['runs'] if not r.get('share',True) for a in r['attempts']}
    assert private == recovered
    result = dict(private_from_oracle_alone=recovered, sha256sums=pin, arithmetic=audit_arithmetic(v, data['runs']),
                  requests=audit_requests(data), independently_reconstructed_initial_values=v[0])
    print(json.dumps(result,indent=2,sort_keys=True))

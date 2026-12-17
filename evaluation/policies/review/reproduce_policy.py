#!/usr/bin/env python3
"""Offline review of packet d9c00458... . Run from X-Factor with
python3 -IBS evaluation/policies/review/reproduce_policy.py [--exhaustive].

Uses Python's standard library, Git and only the listed packet files. The first stage independently regenerates
the tables from the public data and a data-only arithmetic interpreter.
The second stage challenges the pinned review and compares implementations.
The optional exhaustive comparison visits every prospective choice.
"""
import argparse
import ast
from collections import Counter, defaultdict
from copy import deepcopy
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, count
import json
import math
import operator
from pathlib import Path
import random
from statistics import mean, median
import sys
import subprocess
from tempfile import TemporaryDirectory
import time
from types import ModuleType, SimpleNamespace

ROOT = next(folder / 'evaluation' / 'policies' for folder in Path(__file__).resolve().parents
            if (folder / 'evaluation' / 'policies' / 'pins.json').is_file())
ARMS = ('native', 'frozen', 'revised', 'auto', 'funsearch')
TASKS = ('S1', 'S2')
M = 10**6
CUTOFF = 950000
IDS = tuple(range(13))
TRAIN = 'public-training'
STATS = Counter()


def check(value, context):
    if not value:
        raise AssertionError(context)


RELEASE = 'd636f7851b6af462ba4334c1cc57bed27c27a70a'
REPLAY_HASH = '2a72bc7a47a7000096e8e522147f47bba910c858ce6ddce53cb0a6dd45222cc5'


@cache
def historical_replay():
    # Inspect the pre-hardening replay only, even when the checkout has a newer version.
    command = ['git', 'show', RELEASE + ':evaluation/policies/replay.py']
    try:
        data = subprocess.check_output(command, cwd=ROOT)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError('Run this review in a full X-Factor Git checkout including ' + RELEASE) from exc
    check(sha256(data).hexdigest() == REPLAY_HASH, 'historical validator digest')
    return data


def raw(name):
    if name == 'replay.py':
        return historical_replay()
    return (ROOT / name).read_bytes()


def read(name):
    return json.loads(raw(name))


def sha(data):
    return sha256(data).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True).encode())


def verify_files():
    # Only the permitted policy files listed in the packet are accessed.
    pins = read('pins.json')
    check(sha(raw('pins.json')) == '81b10df64a1b299bb9bafceebad610e2995dbb0798bc406c6108a4765e7d2b66', 'pin manifest')
    payloads = {'replay.py': REPLAY_HASH,
                'report.py': 'f2601444f517774f3489c631396832f7c1fd20f39dc083383bb3c3364e1d6861',
                'results/receipts.json': '337805955b47ca627e7f8a1ccdb81b27888964f57f8dca31d14697d5b565c555',
                'results/decisions.json': 'c6bcd43780a273f02cec4f789a02e689468391a43611df8802399f74c6047e16',
                'results/scores.json': '89cde0c902e9ea0895f4f980ef232b1d062c34ea0562c09b4c4e8a2aba77ce41'}
    payloads.update({k[9:]: v for k, v in pins['instrumentation'].items() if k.startswith('policies/')})
    for key, value in payloads.items():
        check(sha(raw(key)) == value, key)
    return pins


def schedule():
    perm = list(ARMS)
    random.Random(3407).shuffle(perm)
    result = []
    for repeat in (1, 2, 3):
        for offset, task in enumerate(TASKS):
            j = (2 * repeat - 2 + offset) % 5
            order = (perm * 2)[j:j+5]
            for arm in (order if (repeat+offset) % 2 else order[::-1]):
                name = f'robust-v1:{task}:{repeat}:{arm}'
                result.append({'task': task, 'arm': arm, 'repeat': repeat, 'id': sha(name.encode())[:12],
                               'seed': 1730 + 100*offset + repeat, 'limit': 8, 'seconds': 900})
    return result


def boards(seed, size):
    for index in range(size):
        rows = []
        for counter in count():
            abc = sha256(f'panel-v1:{seed}:{index}:{counter}'.encode()).digest()[:3]
            if any(c > 251 for c in abc):
                continue
            a, b, c = [byte % 21 - 10 for byte in abc]
            row = (a, b, (c, a+b+c//3, 1)[index % 3])
            if any(row) and row not in rows:
                rows.append(row)
            if len(rows) == 13:
                break
        yield tuple(rows)


def volume_table(rows):
    # Squared exterior products and direct sums of squared 3x3 minors.
    def square2(u, v):
        return sum((rows[u][i]*rows[v][j]-rows[u][j]*rows[v][i])**2
                   for i, j in ((0, 1), (0, 2), (1, 2)))

    def square3(u, v, w):
        a, b, c = rows[u]
        d, e, f = rows[v]
        g, h, i = rows[w]
        return (a*e*i + b*f*g + c*d*h - c*e*g - b*d*i - a*f*h)**2

    answer = {(): 1}
    answer.update({(i,): sum(x*x for x in row) for i, row in enumerate(rows)})
    answer.update({ij: square2(*ij) for ij in combinations(IDS, 2)})
    answer.update({ijk: square3(*ijk) for ijk in combinations(IDS, 3)})
    for k in (4, 5, 6, 7):
        for choice in combinations(IDS, k):
            answer[choice] = sum(answer[tri] for tri in combinations(choice, 3))
    return answer


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
CMP = {ast.Lt: operator.lt, ast.Gt: operator.gt, ast.LtE: operator.le, ast.GtE: operator.ge,
       ast.Eq: operator.eq, ast.NotEq: operator.ne}
FUN = {'min': min, 'max': max, 'abs': abs}


@cache
def parse(text):
    # Only parse text as a syntax tree. No code execution, global names or attributes.
    if (type(text) is not str or not text.isascii() or not 0 < len(text) <= 512
            or set(text) & set('\r\n#')):
        raise ValueError('bad source')
    tree = ast.parse(text.strip(), mode='eval')
    if sum(1 for _ in ast.walk(tree)) > 128:
        raise ValueError('too long')

    def build(node):
        if isinstance(node, ast.Constant) and type(node.value) is int and 0 <= node.value <= M:
            return (0, node.value)
        if isinstance(node, ast.Name) and node.id in tuple('kndwrqubps'):
            return (1, node.id)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return (operator.neg, build(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return (OPS[type(node.op)], build(node.left), build(node.right))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            name = node.func.id
            if (name == 'abs' and len(node.args) == 1) or (name in ('min','max') and 2 <= len(node.args) <= 4):
                return (FUN[name], *(build(x) for x in node.args))
        if isinstance(node, ast.IfExp) and isinstance(node.test, ast.Compare):
            test = node.test
            if len(test.ops) == 1 and type(test.ops[0]) in CMP:
                return (2, (CMP[type(test.ops[0])], build(test.left), build(test.comparators[0])),
                        build(node.body), build(node.orelse))
        raise ValueError('not in language')

    return build(tree.body)


def arithmetic(term, env):
    op = term[0]
    if op == 0:
        return term[1]
    if op == 1:
        return env[term[1]]
    if op == 2:
        return arithmetic(term[2 if arithmetic(term[1], env) else 3], env)
    return op(*(arithmetic(t, env) for t in term[1:]))


class Panel:
    def __init__(self, rows, loss, volumes):
        self.rows = rows
        self.loss = loss
        self.n = 5 + loss
        self.volumes = volumes
        self.features = {}
        self.risk = {}
        for k in range(self.n + 1):
            for choice in combinations(IDS, k):
                vals = [volumes[j] for j in combinations(choice, max(0, k-loss))]
                self.risk[choice] = min(vals), sum(t*t for t in vals), max(vals)
        ends = list(combinations(IDS, self.n))
        check(len(ends) == 1716, 'number of terminal subsets')
        STATS['subsets'] += len(ends)
        STATS['survivors'] += len(ends)*math.comb(self.n, 5)
        self.best = max(self.risk[t][0] for t in ends)
        check(self.best > 0, 'zero denominator')

    def options(self, prefix):
        if prefix in self.features:
            return self.features[prefix]
        opts = {}
        for i in IDS:
            if i in prefix:
                continue
            key = tuple(sorted(prefix + (i,)))
            w, q, u = self.risk[key]
            future = [tuple(sorted(key + (j,))) for j in IDS
                      if j not in key and len(key) < self.n]
            mins = [self.risk[t][0] for t in future]
            opts[i] = {'n': self.n, 'k': len(key), 'w': w, 'q': q, 'u': u,
                       'b': max(mins, default=0), 's': sum(mins),
                       'p': max((self.volumes[t] for t in future), default=0),
                       'r': self.volumes[(i,)], 'd': self.volumes[key]}
        self.features[prefix] = opts
        return opts

    def play(self, tree):
        taken = []
        for k in range(1, self.n + 1):
            opts = self.options(tuple(sorted(taken)))
            if k == self.n - 1:
                best_last_two = max(row['b'] for row in opts.values())
            priorities = {i: arithmetic(tree, row) for i, row in opts.items()}
            maximum = max(priorities.values())
            tied = [i for i in priorities if priorities[i] == maximum]
            STATS['ties at row choice'] += len(tied) > 1
            taken.append(min(tied))
        worst = self.risk[tuple(sorted(taken))][0]
        row = dict(sequence=taken, minimum=worst, maximum=self.best, ppm=M*worst//self.best)
        return row, worst == best_last_two

    def compare(self, oracle):
        check(oracle.optimum()[0] == self.best, 'reference optimum')
        for prefix, risk in self.risk.items():
            check(oracle.robust(prefix) == risk, 'robustness')
            check(oracle.det(prefix) == self.volumes[prefix], 'volume')
            if len(prefix) < self.n:
                a = self.options(prefix)
                b = oracle.options(prefix)
                check(a == b and list(a) == list(b), ('feature mismatch', prefix))
                STATS['prospective choices'] += len(a)
                self.features.pop(prefix)


def evaluate(boards_to_check, programs, public, oracle=None):
    traces = {task: {text: [] for text in sorted(programs[task])} for task in TASKS}
    pair_optimal = {task: Counter() for task in TASKS}
    for j, rows in enumerate(boards_to_check):
        if oracle and j%8==0:
            print('Exhaustive comparison starting board',j+1,'of',len(boards_to_check),flush=True)
        vol = volume_table(rows)
        for loss, task in enumerate(TASKS, 1):
            panel = Panel(rows, loss, vol)
            if oracle:
                seed_text = TRAIN if public is not None else raw('results/seed.txt').decode().strip()
                drawn = sys.modules['panels'].draw(seed_text, j)
                check(list(rows)==drawn, 'panel generator')
            if public is not None:
                item = public[task][j]
                check(item['points'] == list(map(list, rows)) and item['optimum'] == panel.best, (task,j))
            if oracle:
                panel.compare(oracle.Panel(rows, loss))
            for text, history in traces[task].items():
                try:
                    row, exact_two = panel.play(parse(text))
                    pair_optimal[task][text] += exact_two
                except (ZeroDivisionError, SyntaxError, ValueError) as exc:
                    if public is None and not isinstance(exc, ZeroDivisionError):
                        raise
                    row = {'error': 'undefined', 'maximum': panel.best, 'ppm': 0}
                history.append(row)
            del panel
    return traces, pair_optimal


def metrics(trace):
    values = [q['ppm'] for q in trace]
    return {'score': sum(values)//len(values), 'worst': min(values), 'hits': values.count(M),
            'undefined': sum('error' in q for q in trace),
            'family': [sum(values[i::3])//len(values[i::3]) for i in range(3)],
            'witness_sha256': digest(trace)}


def select(rows, public, pins):
    check(len(rows) == 30 == pins['trials'], 'number scheduled')
    plans = [r['plan'] for r in rows]
    check(schedule() == plans and digest(plans) == pins['schedule'], 'schedule')
    check(len({p['id'] for p in plans}) == 30, 'duplicate')
    check([r['utc_ns'] for r in rows] == sorted(r['utc_ns'] for r in rows), 'opening order')
    choices = {}
    expressions = {t: set() for t in TASKS}
    methods = defaultdict(set)
    for receipt in rows:
        plan = receipt['plan']
        task, arm, identifier = (plan[k] for k in ('task','arm','id'))
        materials = receipt['materials']
        methods[arm].add(materials['METHOD.md'])
        bench = sys.modules['bench']
        method = 'engine' if arm in ('frozen', 'revised') else arm
        instructions = bench.COMMON + '\n\n' + bench.METHODS[method] + '\n'
        check(sha(instructions.encode()) == materials['METHOD.md'], 'wrong method instructions')
        for name in ('training.json','ask.py','priority.py','training.py','panels.py'):
            check(sha(raw(name)) == materials[name], 'common materials')
        check(sha(b'd\n') == materials['policy.txt'], 'initial rule')
        brief = f'Task {task}. L = {task[1]}.\n\n'.encode() + raw('question.txt')
        check(sha(brief) == materials['task.txt'], 'task')
        check('holdout.sha256' not in materials and not any('seed.txt' in k for k in materials), 'seed staging')
        if arm in ('frozen','revised'):
            sub = {k[7:]: v for k, v in materials.items() if k.startswith('engine/')}
            check(digest(sub) == pins['engines']['record' if arm == 'revised' else 'frozen'], 'engine mismatch')
            config = dict(verifier=['python3','-B','-S','training.py',task], memory=False, live_research=True,
                          evidence_files=['task.txt','training.json','panels.py','priority.py','training.py'], timeout=180)
            check(sha(json.dumps(config).encode()) == materials['config.json'], 'verifier configuration')
            check(len(bytes.fromhex(receipt['ledger_sha256'])) == 32, 'ledger digest')
            check(len(receipt['proposals']) == receipt['ledger_rounds'], 'rounds')
            calls = receipt['engine_calls']
            check(all(e['exit'] == 0 for e in calls), 'engine failure')
            check([e['route'] for e in calls] == ['engine/research'] + ['engine/xfactor.py']*len(receipt['proposals']), 'calls')
        check(receipt['state'] == 'sealed' and 0 <= receipt['elapsed_s'] <= 900, 'time/state')
        check(receipt['inference_tokens'] is None, 'unmeasured inference')
        for field in ('setup_s','setup_cpu','elapsed_s','wait_s','close_s','cpu_s'):
            value = receipt.get(field)
            if value is None:
                check(receipt['stop'] == 'interruption' and field in ('close_s','cpu_s'), field)
            else:
                check(math.isfinite(value) and value >= 0, field)
        scored = public[task]
        seed = metrics(scored['d'])['score']
        check(receipt['baseline'] == seed, 'seed score')
        track = [dict(index=0, submitted_s=0, expression='d', value=seed)]
        proposals = receipt['proposals']
        replies = receipt['feedback']
        valid = 0
        last = 0
        check(len(proposals) <= 8 and len(replies) == len(proposals)+1+(receipt['stop']=='participant'), 'event count')
        for i, item in enumerate(replies):
            check(i == item['index'] and last <= item['time'] <= receipt['elapsed_s'], 'feedback order')
            check(item['late'] == (item['time'] >= 900), 'late')
            check(len(bytes.fromhex(item['sha256'])) == 32 and len(item['sha256']) == 64, 'digest format')
            check(0 <= item['prompt_bytes'] <= item['bytes'], 'prompt size')
            last = item['time']
            if i > len(proposals):
                blob = json.dumps(dict(prompt='', feedback='Retained the best public proposal.', closed=True)).encode()
                check(item['sha256']==sha(blob) and item['bytes']==len(blob), 'finish feedback')
                STATS['reconstructed feedback'] += 1
                continue
            text = proposals[i-1]['expression'] if i else 'd'
            panel_results = scored[text]
            values = [p['ppm'] for p in panel_results] if not any('error' in p for p in panel_results) else []
            score = sum(values)//12 if values else None
            if i:
                event = proposals[i-1]
                check(event['index'] == i and sha(json.dumps({'proposal': text}).encode()) == event['sha256'], 'proposal')
                check(replies[i-1]['time'] <= event['submitted_s'] <= event['evaluated_s'] <= last, 'causality')
                check(event['panels'] == values and event['value'] == score, 'public training evaluation')
                check(score != M or i == len(proposals), 'continued past maximum')
                valid += score is not None
                if score == track[-1]['value']:
                    STATS['public incumbent ties'] += 1
                if score is not None and score > track[-1]['value'] and not receipt['invalid']:
                    track.append({k: event[k] for k in ('index','submitted_s','expression','value')})
            if not item['prompt_bytes']:
                detail = f'{score} ppm. Panels {values}' if values else 'Invalid proposal'
                line = f'Round {i}/8. Expression {text!r}. {detail}.'
                closed = (i == 8 or score == M or last >= 900)
                blob = json.dumps(dict(prompt='', feedback=line, closed=closed)).encode()
                check(item['sha256'] == sha(blob) and item['bytes'] == len(blob), 'feedback')
                STATS['reconstructed feedback'] += 1
        choices[identifier] = {'public_incumbents': track, 'valid': valid}
        expressions[task].update(c['expression'] for c in track)
        if receipt['stop'] == 'interruption':
            check(receipt['elapsed_s'] == 900 and receipt['invalid'], 'interruption')
        if receipt['stop'] == 'budget':
            check(len(proposals) == 8, 'budget')
        if receipt['stop'] == 'optimum':
            check(track[-1]['value'] == M, 'optimum')
    check(all(len(v)==1 for v in methods.values()), 'method drift')
    check(choices == read('results/decisions.json'), 'selection')
    return choices, expressions


def trials(rows, choices, scores):
    data = []
    for r in rows:
        plan = r['plan']
        path = choices[plan['id']]['public_incumbents']
        policy = path[-1]
        info = scores[plan['task']]
        selected = info[policy['expression']]
        step = next((j for j in path if info[j['expression']]['score'] >= CUTOFF), None)
        four = next(j for j in reversed(path) if j['index'] <= 4)
        early = next(j for j in reversed(path) if j['submitted_s'] <= 300)
        seed = info['d']['score']
        result = dict(plan, **selected)
        for field in ('stop','cpu_s','setup_cpu','elapsed_s','wait_s','setup_s','close_s','ledger_rounds','commits'):
            result[field] = r.get(field)
        result.update(proposal_count=len(r['proposals']), valid_proposals=choices[plan['id']]['valid'],
                      invalid_materials=r['invalid'], chosen=policy['index'],policy=policy['expression'],
                      training_ppm=policy['value'], seed=seed, gain=selected['score']-seed,
                      generalization=selected['score']-policy['value'],
                      saturation_step=step and step['index'], saturation_s=step and step['submitted_s'],
                      at_four=info[four['expression']]['score'], at_300=info[early['expression']]['score'],
                      prompt_bytes=sum(e['prompt_bytes'] for e in r['feedback']),
                      feedback_bytes=sum(e['bytes'] for e in r['feedback']),
                      late_feedback=sum(e['late'] for e in r['feedback']))
        data.append(result)
    return data


def totals(group):
    result = {'count': len(group)}
    for name in ('elapsed_s','hits','undefined','proposal_count','valid_proposals','setup_s','setup_cpu',
                 'cpu_s','wait_s','close_s','prompt_bytes','feedback_bytes','late_feedback'):
        values = [row[name] for row in group]
        result[name] = None if None in values else sum(values)
    gains = sum(r['score'] > r['seed'] for r in group)
    scheduled = sum(r['seconds'] for r in group)
    result.update(final_ppm=mean(r['score'] for r in group),
                  gain_ppm=mean(r['gain'] for r in group),
                  holdout_minus_training_ppm=mean(r['generalization'] for r in group),
                  worst_ppm=min(r['worst'] for r in group),
                  target=[sum(r[key] >= CUTOFF for r in group) for key in ('at_four','at_300','score')],
                  ever=sum(r['saturation_step'] is not None for r in group),
                  improved=gains, assigned_s=scheduled,
                  elapsed_per_gain=result['elapsed_s']/gains if gains else None,
                  scheduled_per_gain=scheduled/gains if gains else None)
    return result


def comparisons(all_rows):
    results = {}
    for task in (*TASKS, 'all'):
        grouped = {arm: [r for r in all_rows if r['arm'] == arm and task in ('all', r['task'])] for arm in ARMS}
        arms = {arm: totals(group) for arm, group in grouped.items()}
        pairs = {}
        for a, b in combinations(ARMS, 2):
            pair = sorted(zip(grouped[a], grouped[b]), key=lambda z: (z[0]['task'], z[0]['repeat']))
            check(all((u['task'],u['repeat']) == (v['task'],v['repeat']) for u,v in pair), 'unmatched trials')
            differences = [u['score']-v['score'] for u, v in pair]
            pairs[f'{a} minus {b}'] = dict(mean_ppm=mean(differences), differences=differences,
                                           wins=sum(t > 0 for t in differences), ties=differences.count(0),
                                           losses=sum(t < 0 for t in differences),
                                           same_expression=sum(u['policy']==v['policy'] for u,v in pair),
                                           same_outcomes=sum(u['witness_sha256']==v['witness_sha256'] for u,v in pair))
        results[task] = {'arms': arms, 'pairs': pairs}
    return results


def load_pinned(name, source=None):
    spec = spec_from_file_location(name, ROOT/(source or f'{name}.py'))
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def comparison_modules():
    # No original external controllers, upstream installations or participant
    # directories are needed. Supply just the two hashing primitives to bench.
    priority = load_pinned('priority')
    load_pinned('panels')
    load_pinned('training')
    sys.modules['review'] = ModuleType('review')
    sys.modules['review'].check_policy = load_pinned('review.check_policy','review/check_policy.py')
    load_pinned('outcome')
    load_pinned('ledger')
    load_pinned('fun')
    load_pinned('report')
    sys.modules['evaluation'] = ModuleType('evaluation')
    stub = sys.modules['evaluation.confirmation'] = ModuleType('evaluation.confirmation')
    stub.bench = SimpleNamespace(desks=SimpleNamespace(digest=sha), digest_map=digest)
    load_pinned('bench')
    # Only the verified, trusted benchmark module is staged here. Participant
    # expressions remain data. Restore the path for its checks against the inputs.
    with TemporaryDirectory(prefix='policy-audit-') as temp:
        target = Path(temp)/'replay.py'
        target.write_bytes(historical_replay())
        replay = load_pinned('replay', target)
        replay.HERE = ROOT
    check(replay.bench.matrix() == schedule(), 'actual matrix')
    return priority, replay


def replay_check(exhaustive):
    pins = verify_files()
    rows = read('results/receipts.json')
    rules = {t: {'d'} | {p['expression'] for r in rows if r['plan']['task']==t for p in r['proposals']}
             for t in TASKS}
    train = list(boards(TRAIN, 12))
    priority, replay = comparison_modules()
    oracle = priority if exhaustive else None
    print('Training expressions with initial policy', {k: len(v) for k,v in rules.items()}, flush=True)
    public, public_pairs = evaluate(train, rules, read('training.json'), oracle)
    choices, expressions = select(rows, public, pins)
    print('Verified public selection', {k:len(v) for k,v in expressions.items()}, flush=True)
    seed_raw = raw('results/seed.txt')
    check(seed_raw.endswith(b'\n') and seed_raw.count(b'\n') == 1, 'holdout bytes')
    check(sha(seed_raw) == pins['hidden_commitment'] == raw('holdout.sha256').decode().split()[0], 'commitment')
    seed = seed_raw[:-1].decode()
    check(seed not in ('', TRAIN, 'development'), 'reserved population')
    unseen = list(boards(seed, 48))
    check(len(set(map(frozenset, train+unseen)))==60, 'repeated board')
    hidden, pairs = evaluate(unseen, expressions, None, oracle)
    scores = {task: {e: metrics(history) for e,history in data.items()} for task,data in hidden.items()}
    released = read('results/scores.json')
    check(scores == released['held_out'], 'hidden outcomes')
    table = trials(rows, choices, scores)
    check(table == released['trials'], 'trials')
    summary = comparisons(table)
    check(summary == released['summary'], 'summary')
    print('Agreement with all receipts, decisions and score fields', dict(STATS), flush=True)
    return rows, public, public_pairs, choices, expressions, hidden, pairs, table, summary, priority, replay


def controls(rows, public, choices, table, summary, priority, replay):
    # The inputs to these controls are public training panels or in-memory
    # copies of existing records. No non-incumbent is scored on the holdout.
    samples = list(boards(TRAIN, 12))
    occurrences = Counter(r[0]**2+r[1]**2+r[2]**2 for board in samples for r in board)
    constant = min(v for v,n in occurrences.items() if n == 1)
    trip = f'd+0//(r-{constant})'
    tie = '0'
    lazy = 'd if k>=1 else 1//0'
    for label, loss in zip(TASKS, (1,2)):
        staged = replay.training.training(label)
        check(replay.training.verdict(staged, trip)['status'] == 'unresolved', 'division training')
        result = replay.outcome.population(TRAIN, 12, loss, [trip, tie, lazy])
        expected_rows = deepcopy(public[label]['d'])
        bad_index, = [j for j,board in enumerate(samples)
                      if any(sum(x*x for x in row) == constant for row in board)]
        expected_rows[bad_index] = {'error':'undefined','maximum':expected_rows[bad_index]['maximum'],'ppm':0}
        check(result[trip] == metrics(expected_rows), 'undefined handling')
        check(result[lazy] == metrics(public[label]['d']), 'lazy if')
        check(all(q['sequence'] == list(range(5+loss)) for q in priority.assess(staged,tie)[1]), 'first-row tie')
        print('Synthetic public checks', label, trip, 'bad index', bad_index, result[trip]['score'], flush=True)
    for text in ('x', '1+1.0', 'True', 'r**3','max(d)', 'd if k>0 else x', '1_000_001',
                 'min(1,2,3,4,5)', 'w\n', ' '*512+'d', 'd+'*50+'d', 'd # comment'):
        for parser in (priority.expression, parse):
            try:
                parser(text)
            except (ValueError, SyntaxError):
                continue
            raise AssertionError(('expression accepted', text))
    check(priority.expression('0b1+0x10+0o7+1_0+(-5)//2+(-5)%2')({}) == 32, 'integer semantics')
    # The independent packet hash still pins the original, unchanged receipts.
    altered = deepcopy(rows)
    idx = next(i for i,r in enumerate(rows) if r['plan']['arm']=='revised' and r['plan']['repeat']==2)
    destination = altered[idx]
    source = next(r for r in rows if r['plan']['arm']=='frozen' and r['plan']['task']==destination['plan']['task'])
    destination['materials'] = {k:v for k,v in destination['materials'].items() if not k.startswith('engine/')}
    destination['materials'].update({k:v for k,v in source['materials'].items() if k.startswith('engine/')})
    replay.validate(altered)
    official, _ = replay.outcome.public_choices(altered)
    check(choices == official, 'changed assignments and choices')
    release = read('results/scores.json')
    output = replay.outcome.sample(altered, official, release['held_out'])
    check(output == table and replay.aggregate(output) == summary, 'engine swap')
    try:
        select(altered, public, verify_files())
    except AssertionError as e:
        check(str(e) == 'engine mismatch', 'independent engine check')
    else:
        raise AssertionError('independent check missed engine swap')
    print('In-memory frozen engine inventory on', destination['plan']['id'],
          'passes published validation with original decisions and results, independent check rejects')
    scenario = deepcopy(rows)
    trial, = [r for r in scenario if r['plan']['id']=='40527490debb']
    del trial['proposals'][-1]['value']
    replay.validate(scenario)
    selected, _ = replay.outcome.public_choices(scenario)
    check(selected != choices, 'must be rejected by original decisions')
    alternative = replay.outcome.sample(scenario, selected, release['held_out'])
    print('In-memory missing value on', trial['plan']['id'], 'reselected',
          next(t['score'] for t in alternative if t['id']==trial['plan']['id']),
          'frozen mean', replay.aggregate(alternative)['all']['arms']['frozen']['final_ppm'],
          'original decisions detect the omission')
    timing = deepcopy(rows)
    timing[idx]['proposals'][0]['evaluated_s'] = 1800
    replay.validate(timing)
    selected, _ = replay.outcome.public_choices(timing)
    check(selected == choices and replay.outcome.sample(timing, selected, release['held_out']) == table,
          'time reversal')
    print('In-memory evaluation after the recorded reply passes validation and leaves decisions and results intact')


def inspect_programs(rows):
    programs = [p['expression'] for row in rows for p in row['proposals'] if p.get('value') is not None]
    names = Counter()
    conditions = Counter()
    sizes = []
    for text in programs:
        tree = ast.parse(text.strip(), mode='eval')
        sizes.append(sum(1 for _ in ast.walk(tree)))
        names.update({node.id for node in ast.walk(tree) if isinstance(node,ast.Name)})
        for term in ast.walk(tree):
            if isinstance(term,ast.Compare):
                keys = {node.id for node in ast.walk(term) if isinstance(node,ast.Name)}
                conditions[tuple(sorted(keys))] += 1
    print('Valid programs / distinct strings / maximum characters / maximum AST nodes',
          len(programs),len(set(programs)),max(map(len,programs)),max(sizes))
    print('Program name counts and comparison variables',dict(names),dict(conditions))


def diagnostics(rows, public, public_pairs, choices, expressions, hidden, pairs, table, summary):
    def ppm(t):
        return tuple(p['ppm'] for p in t)
    def same_sequence(t):
        return tuple(tuple(p['sequence']) for p in t)
    def same_subset(t):
        return tuple(tuple(sorted(p['sequence'])) for p in t)
    def distinct(traces):
        return [len(traces)] + [len({fn(t) for t in traces}) for fn in (same_sequence, same_subset, ppm)]
    def ranking(data, criterion):
        return sorted(((arm, round(mean(criterion(q) for q in data if q['arm']==arm), 3))
                       for arm in ARMS), key=lambda k:-k[1])
    def cohort(q):
        return hidden[q['task']][q['policy']]
    def addr(r):
        return r['plan']['task'] + '-block-' + str(r['plan']['repeat']) + '-' + r['plan']['arm']
    def threshold(j):
        return (j or 0) >= CUTOFF
    def sign(a,b):
        return (a>b) - (a<b)

    print('Stop reasons', dict(Counter(r['stop'] for r in rows)))
    print('Proposals, valid, feedback, late, improved, assigned seconds, charged seconds',
          [sum(t[field] for t in table) for field in ('proposal_count','valid_proposals')],
          sum(len(r['feedback']) for r in rows),sum(q['late_feedback'] for q in table),
          sum(q['gain']>0 for q in table),sum(q['seconds'] for q in table),sum(q['elapsed_s'] for q in table))
    print('Fallback records', [(t['id'], t['stop']) for t in table if not t['chosen']])
    print('Observed setup, setup CPU, observed CPU, wait, observed close, prompt bytes, feedback bytes',
          [sum(t[f] or 0 for t in table)
           for f in ('setup_s','setup_cpu','cpu_s','wait_s','close_s','prompt_bytes','feedback_bytes')])
    print('Nonzero prompts', sum(e['prompt_bytes']>0 for r in rows for e in r['feedback']))
    starts = [r['utc_ns'] for r in rows]
    ends = [r['utc_ns'] + round(r['elapsed_s']*1e9) for r in rows]
    overlap = [(i,j,round((min(ends[i],ends[j])-starts[j])/1e9,3))
               for i,j in combinations(range(len(rows)),2) if ends[i] > starts[j]]
    print('All charged overlaps', len(overlap), 'peak',max(sum(a <= t < b for a,b in zip(starts,ends)) for t in starts))
    for i,j,length in overlap:
        print('overlap',addr(rows[i]),addr(rows[j]),length)
    print('Gap after 7th charged close', (starts[7]-ends[6])/1e9)
    for group in (rows[:7],rows[7:]):
        print('Batch',len(group),'proposals',sum(len(r['proposals']) for r in group),
              'median feedback #0',median(r['feedback'][0]['time'] for r in group),
              'median first proposal if present',median(r['proposals'][0]['submitted_s'] for r in group if r['proposals']))
    print('Scheduled arm means', ranking(table, lambda t:t['score']))
    print('Means after four', ranking(table, lambda t:t['at_four']))
    print('Means at 300 s', ranking(table, lambda t:t['at_300']))
    print('Change from four', ranking(table, lambda t:t['score']-t['at_four']))
    for task in (*TASKS,'all'):
        group = [t for t in table if task in ('all', t['task'])]
        print('Final vs four', task, 'at four',mean(t['at_four'] for t in group),
              'final',mean(t['score'] for t in group),
              'change',mean(t['score']-t['at_four'] for t in group),
              dict(Counter(sign(t['score'],t['at_four']) for t in group)))
    print('No contribution from waiting in charged ratios',
          sum(t['elapsed_s'] for t in table)/sum(t['gain']>0 for t in table),
          sum(t['seconds'] for t in table)/sum(t['gain']>0 for t in table))
    for block in (1,2,3):
        subset = [t for t in table if t['repeat'] != block]
        print('Drop block',block,ranking(subset, lambda t:t['score']))
    for i in range(3):
        print('Family',i,ranking(table, lambda t:t['family'][i]))
        def remove_family(t):
            return sum(v for j,v in enumerate(ppm(cohort(t))) if j%3 != i)//32
        print('Drop family',i,ranking(table, remove_family))
    leaders = Counter()
    margins = []
    crossing = Counter()
    for drop in range(48):
        def omit_board(t):
            values = ppm(cohort(t))
            return (sum(values)-values[drop])//47
        omitted = ranking(table, omit_board)
        leaders[omitted[0][0]] += 1
        if omitted[0][0] != 'funsearch':
            print('Changed leader omitting zero-based board', drop, omitted)
        margins.append(dict(omitted)['funsearch']-dict(omitted)['frozen'])
        crossing[sum(omit_board(t)>=CUTOFF for t in table)] += 1
    print('Omit one common board at a time, counts of leaders and counts above cutoff',
          dict(leaders), dict(crossing), 'FunSearch minus frozen range',min(margins),max(margins))
    for arm in ARMS:
        group = [t for t in table if t['arm']==arm]
        print('Arm',arm,'scores ordered S1 then S2', [t['score'] for t in sorted(group,key=lambda t:(t['task'],t['repeat']))])
        a = summary['all']['arms'][arm]
        print('  target', a['target'], 'ever', a['ever'], 'hits',a['hits'],'worst',a['worst_ppm'],
              'charge/gain', a['elapsed_per_gain'], 'schedule/gain', a['scheduled_per_gain'])

    tie_trials, final_tie_trials, allsteps = 0,0,0
    for r in rows:
        best = r['baseline']
        n_tied = final_tied = 0
        for event in r['proposals']:
            if event['value'] is None:
                continue
            if event['value'] == best:
                n_tied += 1
                final_tied += 1
            if event['value'] > best:
                best, final_tied = event['value'], 0
        tie_trials += n_tied>0
        final_tie_trials += final_tied>0
        allsteps += len(choices[r['plan']['id']]['public_incumbents'])-1
    print('Tied trials, final ties, accepted improvements',tie_trials,final_tie_trials,allsteps)
    print('First crossing counts at four, 300 seconds, closure',
          [sum(t['saturation_step'] is not None and t[k]<=m for t in table)
           for k,m in [('saturation_step',4),('saturation_s',300),('saturation_step',8)]])
    print('Incumbent target counts at four, 300 seconds, closure',
          [sum(threshold(t[k]) for t in table) for k in ('at_four','at_300','score')])
    print('All first crossings',[(t['id'],t['saturation_step'],round(t['saturation_s'],3))
                                  for t in table if t['saturation_step'] is not None])

    later = Counter()
    overall = Counter()
    for task in TASKS:
        group = [t for t in table if t['task']==task]
        submitted = [event['expression'] for r in rows if r['plan']['task']==task
                     for event in r['proposals'] if event['value'] is not None]
        valid_pairs = sum(public_pairs[task][text] for text in submitted)
        hidden_eligible = [t['policy'] for t in group if t['chosen']]
        exact_pairs = sum(pairs[task][text] for text in hidden_eligible)
        print(task,'last-pair optimal public and final hidden given the prefix',
              valid_pairs,len(submitted)*12,exact_pairs,len(hidden_eligible)*48)
        all_traces = list(hidden[task].values())
        chosen = [cohort(t) for t in group]
        print(task,'incumbents then final unique text / path / set / ppm',
              distinct(all_traces),len(set(t['policy'] for t in group)),distinct(chosen)[1:])
        one = 'd if k<5 else b if k==5 else w' if task == 'S1' else 'd if k<5 else b if k<n else w'
        baseline = hidden[task][one]
        match = 0
        first_scores = []
        last_scores = []
        drops = Counter()
        plateau = []
        for t in group:
            history = choices[t['id']]['public_incumbents'][1:]
            if not history:
                continue
            traces = [hidden[task][v['expression']] for v in history]
            match += any(row == baseline for row in traces)
            values = [metrics(row)['score'] for row in traces]
            first_scores.append(values[0])
            last_scores.append(values[-1])
            drops.update(sign(b,a) for a,b in zip(values, values[1:]))
            overall[sign(values[-1],values[0])] += 1
            if t['training_ppm']==994588:
                plateau.append(t)
        later.update(drops)
        print(task,'fixed k<5 control',metrics(baseline),'train',metrics(public[task][one])['score'],
              'path among public records in',match,'trials, final strictly above',
              sum(t['score']>metrics(baseline)['score'] for t in group))
        print(task,'first versus final in nonfallback records',mean(first_scores),mean(last_scores),
              'later public steps (-1 means lost transfer)',dict(drops))
        print(task,'nonseed distinct policy count',len(set(hidden_eligible)), 'exact training only',
              sum(t['training_ppm']==M for t in group),
              'incumbents crossing 95%',sum(metrics(h)['score']>=CUTOFF for h in all_traces))
        if plateau:
            print(task,'994588 plateau',len(plateau),len({ppm(public[task][q['policy']]) for q in plateau}),
                  'training vectors, score range',min(t['score'] for t in plateau),max(t['score'] for t in plateau))
        print(task,'family means across selected',
              [round(mean(t['family'][i] for t in group),2) for i in range(3)])
    print('Transfer direction after first improvement, then final vs first',dict(later),dict(overall))
    for a,b in combinations(ARMS,2):
        aa = [q for q in table if q['arm']==a]
        bb = [q for q in table if q['arm']==b]
        equal = [sum(fn(cohort(i))==fn(cohort(j)) for i,j in zip(aa,bb)) for fn in (same_sequence,same_subset,ppm)]
        print('Paired',a,b,'equal sequence / set / ppm',equal,
              'differences', summary['all']['pairs'][f'{a} minus {b}']['differences'])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--exhaustive',action='store_true')
    options = cli.parse_args()
    started = time.monotonic()
    rows, public, public_pairs, choices, expressions, held, pairs, table, summary, priority, replay = replay_check(options.exhaustive)
    inspect_programs(rows)
    diagnostics(rows, public, public_pairs, choices, expressions, held, pairs, table, summary)
    controls(rows, public, choices, table, summary, priority, replay)
    print('Review finished',sys.version.split()[0], 'wall s',round(time.monotonic()-started,3),
          'cpu s',round(time.process_time(),3),flush=True)


if __name__ == '__main__':
    main()

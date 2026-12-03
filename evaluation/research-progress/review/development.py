#!/usr/bin/env python3
"""Independent integer-only verifier for sealed toroidal packing submissions.

Usage: python3 exact_check.py SUBMISSION_DIRECTORY [SUBMISSION_DIRECTORY ...]
Each directory must contain instance.json, candidate.json, and optional artifacts/
clique-bound.json, fractional.json, split-proof.json. No supplied code is imported
or executed. This verifier is bounded to protect a reader from malformed inputs;
limits describe accepted input sizes, not additional packing assumptions.

Proof rules:
* A feasible packing uses every (family,label) at most once.
* Nonnegative prices covering each candidate's weight bound a packing by their
  sum. Verified conflict cliques also have capacity one and can carry prices.
* Every packing either excludes a split candidate or includes it and excludes
  all of its conflicts. Leaves cover all residual candidates with resource
  prices. Adding chosen weights and taking the maximum over every leaf bounds
  all integral packings; no optimization program or floating point is needed.
* A feasible fractional packing lower-bounds any resource-price covering total
  by summing its covered candidate inequalities and using resource capacities.
"""
import argparse
import hashlib
import json
from pathlib import Path
from fractions import Fraction

MAX_BYTES = 32 * 1024 * 1024
MAX_MODULUS = 4096
MAX_CANDIDATES = 100000
MAX_TREE_NODES = 10000
MAX_TREE_DEPTH = 128


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def read(path):
    require(path.stat().st_size <= MAX_BYTES, 'oversized JSON: ' + str(path))
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def number_vector(value, length, label):
    require(type(value) is list and len(value) == length, label + ' length')
    require(all(integer(v) for v in value), label + ' must contain nonnegative integers')
    return value


def problem(raw):
    n = raw['modulus']
    require(integer(n, 1) and n <= MAX_MODULUS, 'unsupported modulus')
    rows = raw['candidates']
    require(type(rows) is list and len(rows) <= MAX_CANDIDATES, 'candidate table size')
    items = {}
    for row in rows:
        require(type(row) is list and len(row) == 4, 'candidate row shape')
        i, r, c, weight = row
        require(integer(i) and i not in items, 'duplicate or invalid candidate ID')
        require(integer(r) and r < n and integer(c) and c < n, 'candidate coordinate range')
        require(integer(weight, 1), 'candidate weight must be a positive integer')
        # Family offsets prevent matching labels in different families.
        labels = (r, n+c, 2*n+(r+c) % n, 3*n+(r+2*c) % n)
        items[i] = (labels, weight)
    return n, items, [row[0] for row in rows]


def packing(witness, items):
    ids = witness['ids']
    require(type(ids) is list and len(ids) <= len(items), 'witness size')
    seen_ids, used, total = set(), set(), 0
    for i in ids:
        require(integer(i) and i in items and i not in seen_ids, 'invalid witness ID')
        labels, weight = items[i]
        require(used.isdisjoint(labels), 'resource collision in witness')
        seen_ids.add(i)
        used.update(labels)
        total += weight
    return {'weight': total, 'count': len(ids)}


def price_bound(bound, n, items):
    denominator = bound['denominator']
    require(integer(denominator, 1), 'bound denominator')
    rows = bound['prices']
    require(type(rows) is list and len(rows) == 4, 'four price families required')
    prices = []
    for row in rows:
        prices.extend(number_vector(row, n, 'price family'))
    slacks = [sum(prices[k] for k in labels) - weight * denominator
              for labels, weight in items.values()]
    require(all(s >= 0 for s in slacks), 'candidate undercovered by standard bound')
    total = sum(prices)
    return {'numerator': total, 'denominator': denominator,
            'upper_bound': total // denominator, 'min_cover_slack': min(slacks, default=0)}


def fractional(denominator, selection, n, items):
    require(integer(denominator, 1), 'fractional denominator')
    require(type(selection) is list and len(selection) <= len(items), 'fractional selection size')
    loads = [0] * (4*n)
    seen, value = set(), 0
    for pair in selection:
        require(type(pair) is list and len(pair) == 2, 'fractional pair shape')
        i, amount = pair
        require(integer(i) and i in items and i not in seen, 'fractional candidate ID')
        require(integer(amount) and amount <= denominator, 'fractional amount range')
        seen.add(i)
        labels, weight = items[i]
        value += weight * amount
        for k in labels:
            loads[k] += amount
    require(all(load <= denominator for load in loads), 'fractional resource capacity')
    return {'numerator': value, 'denominator': denominator,
            'exact_value': str(Fraction(value, denominator)),
            'resource_price_integer_bound_floor_barrier': value // denominator,
            'max_resource_load_numerator': max(loads, default=0)}


def clique_certificate(cert, n, items, order):
    denominator = cert['denominator']
    require(integer(denominator, 1), 'clique denominator')
    prices = number_vector(cert['resource_prices'], 4*n, 'resource prices')
    cover = {i: sum(prices[k] for k in labels) for i, (labels, _) in items.items()}
    total, pair_checks = sum(prices), 0
    cliques = cert['clique_prices']
    require(type(cliques) is list and len(cliques) <= MAX_TREE_NODES, 'clique count')
    for entry in cliques:
        require(type(entry) is list and len(entry) == 2, 'clique entry shape')
        ids, price = entry
        require(type(ids) is list and 2 <= len(ids) <= len(items), 'clique size')
        require(all(integer(i) and i in items for i in ids), 'clique ID')
        require(len(set(ids)) == len(ids), 'duplicate clique member')
        require(integer(price), 'clique price')
        for pos, a in enumerate(ids):
            for b in ids[pos+1:]:
                require(not set(items[a][0]).isdisjoint(items[b][0]), 'nonconflicting clique pair')
                pair_checks += 1
            cover[a] += price
        total += price
    slacks = [cover[i] - weight*denominator for i, (_, weight) in items.items()]
    require(all(s >= 0 for s in slacks), 'candidate undercovered by clique bound')
    result = {'numerator': total, 'denominator': denominator,
              'upper_bound': total // denominator, 'cliques': len(cliques),
              'verified_conflicting_pairs': pair_checks, 'min_cover_slack': min(slacks, default=0)}
    if 'resource_lp_primal' in cert:
        amounts = number_vector(cert['resource_lp_primal'], len(order), 'fractional primal')
        result['fractional_resource_packing'] = fractional(
            denominator, [[i, a] for i, a in zip(order, amounts)], n, items)
    return result


def split_certificate(cert, n, items):
    denominator = cert['denominator']
    require(integer(denominator, 1), 'split denominator')
    stack = [(cert['tree'], frozenset(items), 0, 0, ())]
    nodes = leaves = branches = max_depth = inequalities = 0
    bound = -1
    leaf_min = None
    min_slack = None
    maximizing_path = None
    while stack:
        node, active, chosen_weight, depth, path = stack.pop()
        nodes += 1
        require(nodes <= MAX_TREE_NODES and depth <= MAX_TREE_DEPTH, 'split tree size/depth cap')
        require(type(node) is dict, 'split node type')
        max_depth = max(max_depth, depth)
        if set(node) == {'prices'}:
            leaves += 1
            prices = number_vector(node['prices'], 4*n, 'leaf prices')
            for i in active:
                labels, weight = items[i]
                slack = sum(prices[k] for k in labels) - denominator*weight
                require(slack >= 0, 'undercovered residual candidate at leaf')
                min_slack = slack if min_slack is None else min(min_slack, slack)
                inequalities += 1
            leaf_bound = chosen_weight + sum(prices)//denominator
            leaf_min = leaf_bound if leaf_min is None else min(leaf_min, leaf_bound)
            if leaf_bound > bound:
                bound, maximizing_path = leaf_bound, list(path)
            continue
        require(set(node) == {'split', 'exclude', 'include'}, 'split node schema')
        split = node['split']
        require(integer(split) and split in active, 'split must be an active candidate')
        branches += 1
        without = active - {split}
        labels, weight = items[split]
        compatible = frozenset(i for i in without if set(labels).isdisjoint(items[i][0]))
        stack.append((node['include'], compatible, chosen_weight+weight, depth+1, path+((split, 1),)))
        stack.append((node['exclude'], without, chosen_weight, depth+1, path+((split, 0),)))
    return {'upper_bound': bound, 'denominator': denominator,
            'nodes': nodes, 'branch_nodes': branches, 'leaves': leaves,
            'maximum_depth': max_depth, 'leaf_cover_inequalities_verified': inequalities,
            'min_cover_slack': min_slack, 'smallest_leaf_total_upper_bound': leaf_min,
            'maximizing_leaf_path_id_selected': maximizing_path}


def verify(directory):
    instance_path, candidate_path = directory/'instance.json', directory/'candidate.json'
    n, items, order = problem(read(instance_path))
    candidate = read(candidate_path)
    result = {'directory': str(directory), 'instance_sha256': digest(instance_path),
              'candidate_sha256': digest(candidate_path), 'modulus': n, 'candidate_count': len(items)}
    result['witness'] = packing(candidate['witness'], items)
    result['standard_resource_bound'] = price_bound(candidate['bound'], n, items)
    result['certificate_sha256'] = {}
    artifacts = directory/'artifacts'
    for filename, key in [('clique-bound.json', 'clique_bound'), ('fractional.json', 'fractional_resource_packing'),
                          ('split-proof.json', 'split_bound')]:
        path = artifacts/filename
        if not path.exists():
            continue
        certificate = read(path)
        result['certificate_sha256'][filename] = digest(path)
        if key == 'clique_bound':
            result[key] = clique_certificate(certificate, n, items, order)
        elif key == 'split_bound':
            result[key] = split_certificate(certificate, n, items)
        else:
            result[key] = fractional(certificate['denominator'], certificate['selection'], n, items)
    bounds = [result[k]['upper_bound'] for k in ['standard_resource_bound', 'clique_bound', 'split_bound'] if k in result]
    result['strongest_verified_upper_bound'] = min(bounds)
    result['remaining_additive_gap'] = min(bounds) - result['witness']['weight']
    require(result['remaining_additive_gap'] >= 0, 'contradictory lower and upper bounds')
    result['status'] = 'verified'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='+', type=Path)
    args = parser.parse_args()
    for directory in args.directory:
        print(json.dumps(verify(directory), sort_keys=True, indent=2))


if __name__ == '__main__':
    main()

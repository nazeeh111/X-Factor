"""Verify the count by enumerating all choices of six blue positions."""
from itertools import combinations
import json
import sys

OBJECTIVE = ("A binary necklace has 14 beads, exactly six of them blue. "
             "How many different necklaces are there if rotations count as the same "
             "and mirror images count as different? Give me a short, reproducible explanation.")


def enumerate_necklaces():
    representatives = set()
    fixed = [0] * 14
    for blue in combinations(range(14), 6):
        word = ''.join('1' if i in blue else '0' for i in range(14))
        rotations = [word[k:] + word[:k] for k in range(14)]
        representatives.add(min(rotations))
        for k, rotation in enumerate(rotations):
            fixed[k] += rotation == word
    return len(representatives), fixed


def verify(packet):
    count, fixed = enumerate_necklaces()
    certificate = packet['response']['certificate']
    if (packet['objective'].strip() == OBJECTIVE and isinstance(certificate, dict)
            and type(certificate.get('count')) is int and certificate['count'] == count
            and certificate.get('fixed_by_rotation') == fixed
            and all(type(x) is int for x in certificate['fixed_by_rotation'])):
        return {'status': 'verified',
                'detail': 'Enumerated all 3,003 placements, canonicalizing only their 14 rotations. The full fixed-point vector agrees.',
                'verified_claim': f'There are {count} rotation classes of 14 beads with six blue, with no quotient by reflection.'}
    return {'status': 'unresolved', 'detail': 'The objective, count or cyclic fixed-point vector disagrees with the enumeration.'}


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        print(json.dumps(verify(json.load(sys.stdin))))
    else:
        count, fixed = enumerate_necklaces()
        print(f'{count} necklaces; placements fixed by rotations 0 through 13: {fixed}')

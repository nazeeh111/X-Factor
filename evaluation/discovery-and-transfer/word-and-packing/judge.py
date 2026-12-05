"""Bridge the same public feasibility check to the X Factor verifier protocol."""
import json
from pathlib import Path
import sys

from grade import packing_score, word_score

if __name__ == '__main__':
    case = Path('case.txt').read_text().strip()
    witness = json.load(sys.stdin)['response'].get('certificate')
    try:
        if not isinstance(witness, dict):
            raise ValueError('Submit the candidate object as the certificate.')
        score = (word_score if case == 'word' else packing_score)(witness)
        print(json.dumps(dict(status='verified', verified_claim=f'Feasible construction with objective {score}.',
            detail='Feasibility checked. Optimality is open.', progress_metric=dict(name='objective',direction='min',scope=case,value={'numerator':score.numerator,'denominator':score.denominator}))))
    except (ValueError, ArithmeticError, KeyError, TypeError) as error:
        print(json.dumps(dict(status='unresolved',detail=str(error))))

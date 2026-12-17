"""Mutate copies in memory to verify the interval and threshold checks."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import importlib.util
import sys
import json

here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cube_review',here/'replay.py')
review=importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
prior=review.inputs(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent.parent)
with redirect_stdout(StringIO()):
    original=review.read_recorded(prior)

def invalid(name,old,new):
    test=dict(original)
    review.require(old in test[name],'missing negative-control target '+name)
    test[name]=test[name].replace(old,new)
    try:
        with redirect_stdout(StringIO()):
            review.census(test,prior)
    except ValueError:
        print('Rejected',name,old,'changed to',new)
        return
    raise RuntimeError('mutation accepted in '+name)

invalid('sweep112','[0,4208966)','[1,4208966)')
invalid('split','queued=148663','queued=148662')
invalid('groups','remaining=103010','remaining=103011')
invalid('regular','completed [0,38467)','completed [0,38466)')
invalid('mixed-first','further111=0','further111=1')
invalid('residual-low','step=1','step=2')
invalid('regular','evals=16744','evals=16743')
invalid('mixed-first','forests=398','forests=399')
invalid('highgen','representatives=9615','representatives=9614')
invalid('residual-low','visited=60075','visited=60074')
invalid('regular','top=108','top=109')
invalid('sweep112','M>=220 remain after upper bound=0','M>=220 remain after upper bound=1')
receipt=json.loads((here/'logs/regular.log').read_text().splitlines()[-1])
for field,value in [('exit',1),('command',['./rows','regular','0','1'])]:
    altered=dict(receipt)
    altered[field]=value
    try:
        review.check_receipt('regular',altered)
    except ValueError:
        print('Rejected changed regular receipt field',field)
    else:
        raise RuntimeError('altered receipt accepted')
print('All fourteen negative controls passed.')

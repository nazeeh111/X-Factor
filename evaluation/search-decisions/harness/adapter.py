"""Adapt the common exact checker to the native reply contract without evaluating twice."""
import json,sys
from pathlib import Path
sys.dont_write_bytecode=True
from checker import evaluate
try:
 packet=json.load(sys.stdin)
 if packet['objective'].strip()!=Path('objective.txt').read_text().strip():
  raise ValueError('Objective differs from the frozen question.')
 score=evaluate({'certificate':packet['response']['certificate']})
 out={'status':'partial','detail':f"Exact {score['metric']}: {score['score']}.",'verified_claim':score['verified_claim']}
 if Path('measure.txt').read_text().strip()=='integer':
  if score['score_denominator']!=1:raise ValueError('Expected an integer measure')
  out['progress_metric']={'name':score['metric'],'scope':score['scope'],'direction':{'minimize':'min','maximize':'max'}[score['direction']],'value':score['score_numerator']}
except (KeyError,TypeError,ValueError) as e:
 out={'status':'unresolved','detail':str(e)}
print(json.dumps(out))

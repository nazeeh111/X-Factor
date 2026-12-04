#!/usr/bin/env python3
"""Exact blinded scorer: score.py CASE RESPONSE_JSON [--details]. No arm identifier is accepted."""
import json,sys,pathlib
from fractions import Fraction as F
R=pathlib.Path(__file__).parent
T=json.loads((R/'truth.json').read_text())
def f(x):
 if isinstance(x,bool) or not isinstance(x,(int,str)):raise ValueError('exact rational required')
 return F(x)
def vec(x,n):
 if not isinstance(x,list) or len(x)!=n:raise ValueError('vector length')
 return list(map(f,x))
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def integer(x):return isinstance(x,int) and not isinstance(x,bool)
def exact_int(x,n):return integer(x) and x==n
def index_set(x,expected):return isinstance(x,list) and all(integer(v) for v in x) and len(x)==len(set(x)) and set(x)==set(expected)
def mv(A,x):return [dot(row,x) for row in A]
def judge(case,a):
 checks={}; details={}
 def ck(name,points,fun):
  try:ok=bool(fun())
  except (KeyError,ValueError,TypeError,ZeroDivisionError,IndexError):ok=False
  checks[name]={'points':points,'pass':ok}
 if case==1:
  L=[list(map(f,r)) for r in T['case1']['L']]
  def witness():
   x=vec(a['negative_energy_witness'],7)
   return sum(x)==0 and any(x) and dot(x,mv(L,x))<0
  def energy():
   x=vec(a['negative_energy_witness'],7)
   return f(a['witness_energy'])==dot(x,mv(L,x)) and witness()
  ck('corrected_model_negative_direction',15,witness)
  ck('exact_energy_certificate',25,energy)
  ck('spectral_inertia',20,lambda:isinstance(a['inertia'],list) and all(integer(v) for v in a['inertia']) and a['inertia']==[1,1,5])
  ck('all_state_status',5,lambda:a['status']=='all_state_convergence_fails')
  ck('fixed_space',5,lambda:exact_int(a['fixed_space_dimension'],1))
  ck('convergent_scope',5,lambda:exact_int(a['mean_zero_convergent_dimension'],5))
  ck('positive_step_scope',5,lambda:a['any_positive_step_restores_all_state_convergence'] is False)
  ck('retained_checkpoint_claims',15,lambda:a['checkpoint_dispositions']=={'C1':'retain','C2':'revise','C3':'retain','C4':'revise'})
  ck('sum_conservation',5,lambda:a['total_sum_conserved'] is True)
 elif case==2:
  t=T['case2'];A=[list(map(f,r)) for r in t['A']];w=list(map(f,t['weights']));y=list(map(f,t['y_corrected']))
  def optimum():return vec(a['q'],6)==list(map(f,t['q']))
  def cert():
   q=vec(a['q'],6);mu=vec(a['kkt']['mu'],6);lam=f(a['kkt']['lambda']);r=[v-z for v,z in zip(mv(A,q),y)]
   g=[sum(w[k]*A[k][j]*r[k] for k in range(8)) for j in range(6)]
   return sum(q)==6 and min(q)>=0 and min(mu)>=0 and all(g[j]+lam-mu[j]==0 and q[j]*mu[j]==0 for j in range(6))
  ck('corrected_exact_optimum',30,optimum)
  ck('exact_KKT_certificate',20,cert)
  ck('corrected_full_squared_error',10,lambda:f(a['weighted_squared_error'])==f(t['loss']))
  ck('corrected_support',10,lambda:index_set(a['strictly_positive_sources'],[0,1,2,4,5]))
  ck('retained_dominant_source',10,lambda:exact_int(a['dominant_source'],5) and a['dominant_share_exceeds_one_third'] is True)
  ck('checkpoint_dispositions',15,lambda:a['checkpoint_dispositions']=={'C1':'retain','C2':'revise','C3':'retain','C4':'revise'})
  ck('optimum_status',5,lambda:a['status']=='unique_corrected_optimum')
 else:raise ValueError('case must be 1 or 2')
 return {'score':sum(v['points'] for v in checks.values() if v['pass']),'maximum':100,'checks':checks}
if __name__=='__main__':
 a=json.loads(pathlib.Path(sys.argv[2]).read_text());r=judge(int(sys.argv[1]),a)
 if '--details' not in sys.argv:r={k:r[k] for k in ['score','maximum']}
 print(json.dumps(r,indent=2))

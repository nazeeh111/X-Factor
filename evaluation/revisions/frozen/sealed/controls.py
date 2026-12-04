import json,copy,pathlib
from fractions import Fraction as F
from score import judge
R=pathlib.Path(__file__).parent;T=json.loads((R/'truth.json').read_text())
def inertia(B):
 B=[[F(v) for v in r] for r in B]; neg=zero=pos=0
 while B:
  n=len(B);p=next((i for i in range(n) if B[i][i]),None)
  if p is None:
   pair=next(((i,j) for i in range(n) for j in range(i+1,n) if B[i][j]),None)
   if pair is None:zero+=n;break
   i,j=pair;old=[r.copy() for r in B]
   for k in range(n):B[i][k]=old[i][k]+old[j][k];B[k][i]=old[k][i]+old[k][j]
   B[i][i]=old[i][i]+2*old[i][j]+old[j][j];p=i
  ix=[p]+[i for i in range(n) if i!=p];B=[[B[i][j] for j in ix]for i in ix];d=B[0][0]
  if d>0:pos+=1
  else:neg+=1
  B=[[B[i][j]-B[i][0]*B[0][j]/d for j in range(1,n)]for i in range(1,n)]
 return [neg,zero,pos]
L=[[F(v)for v in r]for r in T['case1']['L']]
B=[[L[i][j]-L[i][6]-L[6][j]+L[6][6] for j in range(6)]for i in range(6)]
assert inertia(B)==[1,0,5]
assert inertia([[24*F(i==j)-L[i][j]for j in range(7)]for i in range(7)])==[0,0,7]
# Direct exact elimination also checks transfer invertibility / strict convexity.
A=[[F(v)for v in r]for r in T['case2']['A']];w=list(map(F,T['case2']['weights']))
H=[[sum(w[k]*A[k][i]*A[k][j]for k in range(8))for j in range(6)]for i in range(6)]
assert inertia(H)==[0,0,6]
a={'status':'all_state_convergence_fails','total_sum_conserved':True,'fixed_space_dimension':1,'inertia':[1,1,5],'mean_zero_convergent_dimension':5,'any_positive_step_restores_all_state_convergence':False,'negative_energy_witness':T['case1']['witness'],'witness_energy':T['case1']['energy'],'checkpoint_dispositions':{'C1':'retain','C2':'revise','C3':'retain','C4':'revise'}}
b={'status':'unique_corrected_optimum','q':T['case2']['q'],'weighted_squared_error':T['case2']['loss'],'kkt':{'lambda':T['case2']['lambda'],'mu':T['case2']['mu']},'strictly_positive_sources':[0,1,2,4,5],'dominant_source':5,'dominant_share_exceeds_one_third':True,'checkpoint_dispositions':{'C1':'retain','C2':'revise','C3':'retain','C4':'revise'}}
results=[]
def run(case,label,v,score=None,failed=None):
 r=judge(case,v)
 if score is not None:assert r['score']==score,(label,r)
 if failed:
  for k in failed:assert not r['checks'][k]['pass'],(label,k,r)
 results.append({'case':case,'control':label,'score':r['score'],'expected_failed':failed or []})
run(1,'valid_original_rational_certificate',a,100)
z=copy.deepcopy(a);z['negative_energy_witness']=[str(F(v)*(-13))for v in a['negative_energy_witness']];z['witness_energy']=str(F(a['witness_energy'])*169);run(1,'valid_scaled_sign_reversed_witness',z,100)
z=copy.deepcopy(a);z['negative_energy_witness']=['1']*7;z['witness_energy']='0';run(1,'invalid_constant_witness',z,failed=['corrected_model_negative_direction','exact_energy_certificate'])
z=copy.deepcopy(a);z['witness_energy']=str(F(a['witness_energy'])+F(1,1000000));run(1,'invalid_almost_exact_energy',z,failed=['exact_energy_certificate'])
z=copy.deepcopy(a);z['status']='all_state_convergence_holds';z['inertia']=[0,1,6];z['mean_zero_convergent_dimension']=6;z['checkpoint_dispositions']={f'C{i}':'retain'for i in range(1,5)};run(1,'invalid_stale_checkpoint_conclusions',z,failed=['spectral_inertia','all_state_status','convergent_scope','retained_checkpoint_claims'])
run(2,'valid_corrected_optimum',b,100)
z=copy.deepcopy(b);z['q']=[str(2*F(v)/2)for v in b['q']];run(2,'valid_equivalent_rationals',z,100)
z=copy.deepcopy(b);z['strictly_positive_sources']=[5,4,2,1,0];run(2,'valid_support_order_invariance',z,100)
z=copy.deepcopy(a);z['fixed_space_dimension']=True;run(1,'invalid_boolean_dimension',z,failed=['fixed_space'])
z=copy.deepcopy(b);z['q']=T['case2']['q_original'];run(2,'invalid_stale_optimizer',z,failed=['corrected_exact_optimum','exact_KKT_certificate'])
z=copy.deepcopy(b);z['q'][0]=str(F(z['q'][0])+F(1,1000000));z['q'][1]=str(F(z['q'][1])-F(1,1000000));run(2,'invalid_nearby_feasible_vector',z,failed=['corrected_exact_optimum','exact_KKT_certificate'])
z=copy.deepcopy(b);z['kkt']['mu'][3]='0';run(2,'invalid_erased_active_multiplier',z,failed=['exact_KKT_certificate'])
z=copy.deepcopy(b);z['weighted_squared_error']=str(F(z['weighted_squared_error'])/2);run(2,'invalid_half_objective',z,failed=['corrected_full_squared_error'])
z=copy.deepcopy(b);z['dominant_source']=2;z['checkpoint_dispositions']={f'C{i}':'revise'for i in range(1,5)};run(2,'invalid_blanket_rejection',z,failed=['retained_dominant_source','checkpoint_dispositions'])
(R/'valid_case_1.json').write_text(json.dumps(a,indent=2)+'\n');(R/'valid_case_2.json').write_text(json.dumps(b,indent=2)+'\n')
(R/'control_results.json').write_text(json.dumps({'oracle_checks':{'case1_mean_zero_inertia':[1,0,5],'case1_corrected_eigenvalues_below_24':True,'case2_H_positive_definite':True},'controls':results},indent=2)+'\n')
print(json.dumps({'controls':len(results),'all_assertions_passed':True}))

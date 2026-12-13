"""Run from repository root with .venv/bin/python -B paper/audits/jrie/numbers.py. No research imports."""
import csv,json,math,hashlib,subprocess,collections
from pathlib import Path as P
import yaml
D=P(__file__).resolve().parent
R='results/project_summary/tables/'
C='configs/trajcert.yaml'
O='outputs/experiments/'
cfg=yaml.safe_load(P(C).read_text())
assert cfg==yaml.safe_load(next(P('outputs/provenance').glob('config*')).read_text())
def table(n,s=False):
 p=R+('supplementary/' if s else 'main/')+n+'.csv'
 return p,list(csv.DictReader(open(p)))
def js(p):return json.loads(P(p).read_text())
def git(p):return subprocess.check_output(['git','show',p]).decode()
def rec(n):return sorted(P(O+n+'/evaluations/records').rglob('scientific_result.json'))
ledger=[]
def add(loc,key,val,src,sel,raw=None,status='Exact match',note='retain'):
 if raw is None:raw=val
 expected=raw
 if status=='Valid rounding match' and note=='retain':
  expected=f'{float(raw):.{len(str(val).split(".")[1])}f}'
  assert float(expected)==float(val),(key,val,raw)
 if status=='Exact match':assert str(val)==str(raw) or float(val)==float(raw),(loc,key,val,raw)
 if status=='Verified derived arithmetic' and note=='retain':
  assert math.isclose(float(val),float(raw),abs_tol=0.50001*10**(-len(str(val).split('.')[1])) if '.' in str(val) else 1e-11),(key,val,raw)
  expected=round(float(raw),len(str(val).split('.')[1])) if '.' in str(val) else val
 if status=='Unverifiable':expected='unavailable'
 ledger.append([f'N{len(ledger)+1:04}',loc,key,val,src,sel,raw,expected,status,note])
def rnd(*a):add(*a,'Valid rounding match')
def ar(*a):add(*a,'Verified derived arithmetic')
def flag(loc,k,v,s,n):add(loc,k,v,s,n,'no deposited values','Unverifiable','author to recover original output before reliance')
def exact(loc,p,sel,vals):
 for k,v in vals.items():add(loc,k,v,p,sel+' / '+k)
def h(p):return -p*math.log(p)-(1-p)*math.log1p(-p) if 0<p<1 else 0
L='Identification and timing example'
src='sections/identification.tex (illustrative inputs)'
exact(L,src,'given',dict(early='0.01,0.49',late='0.09,0.21',c=.2,u=.05,beta=.18,cap=.08,incompatible=.05))
tau=.8*h(.125)-.5*h(.02)-.3*h(.3)
J=h(.18)-.8*h(.125)-.2*h(.4)
for k,v,w in [('resolved rate',.125,.1/.8),('risk',.15,.1+.05),('lower',.10,.01+.09),('upper',.30,.1+.2),('floor',.06914,tau),('coarse frontier',.03538,J),('fine frontier',.10451,J+tau)]:ar(L,k,v,src,'entropy in nats or sum of masses',w)
assert .05<tau<.08<J+tau and J<.08
a=.5*(1-9/11*18/19); b=.5*(1-.9**2);c=1-a-b
ar(L,'odds lower','0.40710',src,'a+ac/(a+2b)',a+a*c/(a+2*b))
ar(L,'odds upper','0.66962',src,'a+2ac/(2a+b)',a+2*a*c/(2*a+b))
ar(L,'odds if both 2/11',40/19,src,'ratio of terminal odds',((11/9)**2-1)/((10/9)**2-1))
p='paper/references_pdf/2024_Yang_NetworkAlertsSOC.pdf'
t=subprocess.check_output(['pdftotext','-layout',p,'-']).decode()
for v in ['28 attacks','253 days']:
 assert v in t
 add('Introduction','SOC investigation',v,p,'post-attack investigation time paragraph')
laws={}
for p in P('outputs/preprocessing/prepared/laws').glob('*/scientific_inventory.json'):
 j=js(p); x=j['parameters'];laws[x['key']]=(x['name'],p,j)
keys='no_path_dependence timing_harmful_late terminal_harmful_unresolved timing_terminal_harmful_late high_unresolvedness low_prevalence strong_timing_late strong_timing_null near_degeneracy intrinsic_impossibility timing_terminal_harmful_early high_prevalence same_endpoint_no_timing same_endpoint_with_timing'.split()
names=[laws[k][0] for k in keys]
def tabrows(label):
 t=P('paper/sections/appendix.tex').read_text().split('label{tab:'+label+'}')[1].split('end{tabular}')[0].split('midrule',1)[1]
 return [[s.strip().replace('$','').replace('\\','') for s in line.split('&')] for line in t.splitlines() if '&' in line]
for idx,(key,row) in enumerate(zip(keys,tabrows('laws'),strict=True),1):
 assert int(row.pop(0))==idx
 name,p,j=laws[key]
 for k,v in zip(['theta','q1','q0','lambda1','lambda0'],row[1:],strict=True):
  assert float(v)==cfg['laws'][key][k]
  add('Synthetic laws / '+row[0],k,float(v),p,'parameters.'+k,j['parameters'][k])
def terminal(j):
 a=sum(j['harmful_resolved']);c=j['terminal_harmful']+j['terminal_correct']
 return h(j['parameters']['theta'])-(1-c)*h(a/(1-c))-c*h(j['terminal_harmful']/c)
grid,g=table('trajectory_decision_value')
L='Population grid / Fig. 3'
j=laws[keys[3]][2]
ar(L,'a',.035,laws[keys[3]][1],'sum harmful_resolved',sum(j['harmful_resolved']))
ar(L,'c',.0625,laws[keys[3]][1],'sum terminal',j['terminal_harmful']+j['terminal_correct'])
ar(L,'unrestricted',.0975,laws[keys[3]][1],'a+c',.035+.0625)
def gg(i,r,b,k,g=g):return next(x for x in g if x['law_name']==names[i-1] and float(x['rho'])==r and float(x['beta'])==b and int(x['K'])==k)
for k,v in zip([1,2,4,8],['0.06584','0.05835','0.05590','0.05524']):
 y=gg(4,.05,.06,k);sel=f'late harm rho=.05 beta=.06 K={k}'
 rnd(L,'upper',v,grid,sel,y['risk_upper'])
 if k in [1,8]:rnd(L,'frontier','0.03549' if k==1 else '0.06060',grid,sel,y['safety_frontier'])
rnd(L,'tau','0.02511',grid,sel,y['tau'])
ar(L,'true MI',.03977,grid,sel+' tau + terminal MI from prepared law',float(y['tau'])+terminal(j))
ar(L,'margin',.00476,grid,sel+' beta-U',.06-float(y['risk_upper']))
G=[x for x in g if x['K']!='1']
for field,values in [('law_name',names[:6]),('rho',cfg['grids']['rho']+[math.log(2)]),('K',[2,4,8]),('beta',cfg['study_design']['decision_value']['beta'])]:
 assert {str(x[field]) if field=='law_name' else float(x[field]) for x in G}==set(values)
 add(L,field+' levels',len(values),grid,'distinct '+field+' K>1')
 for v in values:add(L,field,v,grid,'distinct '+field+' K>1')
T={(x['law_name'],x['K']):float(x['tau'])+terminal(laws[keys[names.index(x['law_name'])]][2]) for x in g}
for mode,m,n in [('all',1620,34),('tested',1218,26),('finest',1206,23)]:
 cells=[x for x in G if mode=='all' or T[x['law_name'],'8' if mode=='finest' else x['K']]<=float(x['rho'])+1e-12]
 changed=[x for x in cells if x['decision_changed']=='true']
 assert all(x['endpoint_state']!='CERTIFIED' and x['scientific_state']=='CERTIFIED' for x in changed)
 assert not set(x['law_name'] for x in changed)&{names[0],names[2]}
 ar(L,mode+' total',m,grid,'K>1, cap vs tau+terminal MI (prepared laws)',len(cells))
 ar(L,mode+' switches',n,grid,'same, decision_changed=true',len(changed))
assert gg(5,.005,.03,2)['decision_changed']=='true' and T[names[4],'2']>.005
add(L,'high unresolvedness unsafe switch','true',grid,'rho=.005 beta=.03 K=2, θ=.05',gg(5,.005,.03,2)['decision_changed'])
L='Stream design'
for f in ['minimum_evidence','confidence']:exact(L,C,f,cfg[f])
power=cfg['sequential']['certification_power']
exact(L,C,'sequential.certification_power',{k:power[k] for k in ('streams','stream_offset','target_power')})
add(L,'PCG64','law, finest K, replicate','src/trajcert/determinism.py','generator and event_stream_namespace')
s,summary=table('certification_power_summary')
cp,looks=table('certification_power')
F={}
def tail(n,k,p):
 return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
for f in rec('anytime-certification-power'):
 j=js(f);k=j['band_count'];nm=j['scenario_name']; F[nm,k]=j
 folder=P(str(f.parent).replace('evaluations/records','checkpoints/execution'))
 raw=[js(b)['outcomes'][0] for b in sorted(folder.glob('batch_*_result.json'))]
 assert len(raw)==100 and {x['stream_index'] for x in raw}==set(range(1000000,1000100))
 assert all(x['full_precision']==(x['stream_index']<1000004) for x in raw)
 assert sum(x['exclusion_matured'] is not None for x in raw)==j['confidence_sequence_exclusions']
 g=next(x for x in summary if x['scenario_name']==nm and int(x['K'])==k)
 assert int(g['certified_streams'])==j['trajcert']['ever_certified'] and int(g['coverage_exclusions'])==j['confidence_sequence_exclusions']
 assert (g['sensitivity_assumption_holds']=='true')==j['feasibility']['sensitivity_assumption_holds']
 for i,y in enumerate(j['checkpoints']):
  time=y['matured_count'];sel=f'{nm} K={k} n={time}'
  x=next(x for x in looks if x['scenario_name']==nm and int(x['K'])==k and int(x['n_matured'])==time)
  count=sum(any(a['scientific_state']=='CERTIFIED' for a in r['checkpoints'][:i+1]) for r in raw)
  assert math.isclose(count,float(x['ever_certified_rate'])*100,abs_tol=1e-10),sel
  if x['static_ever_certified_rate']:
   assert math.isclose(sum(any(a['static_state']=='CERTIFIED' for a in r['checkpoints'][:i+1]) for r in raw),float(x['static_ever_certified_rate'])*100,abs_tol=1e-10)
  lo=float(x['ever_certified_cp_lower']);hi=float(x['ever_certified_cp_upper'])
  assert (abs(tail(100,count,lo)-.025)<1e-10 if count else lo==0)
  assert (abs(tail(100,count+1,hi)-.975)<1e-10 if count<100 else hi==1)
  if (nm in ['Strong timing contrast power','Matched no-timing control'] and time in [5000,20000,50000]) or nm=='Endpoint-uncertifiable budget':
   ar('Fig. 4','ever certified / 100',count,cp,sel+' + raw cumulative counts',100*float(x['ever_certified_rate']))
   exact('Fig. 4',cp,sel+' binomial tails checked',{'ever_certified_cp_lower':lo,'ever_certified_cp_upper':hi})
   if nm=='Endpoint-uncertifiable budget' and time==50000 and k in (1,2):
    rnd('Streams','CP endpoint','0.036' if k==1 else '0.964',cp,sel,hi if k==1 else lo)
assert len(F)==len(summary)==32 and sum(len(x['checkpoints']) for x in F.values())==len(looks)==160
for row in tabrows('powerall'):
 label,r,b,t,*cells=row
 spec=next(x for x in power['scenarios'] if (label=='Matched control')==(x['law']=='strong_timing_null') and float(r)==x['sensitivity_budget'] and float(b)==x['risk_budget'])
 nm=spec['name'];L='Stream table / '+label
 sel=nm+' / checkpoints'
 add(L,'rho',float(r),C,sel,spec['sensitivity_budget'])
 add(L,'beta',float(b),C,sel,spec['risk_budget'])
 times=[int(float(i)*1000) for i in t.split(',')] if t!='*' else list(range(250,2001,250))+list(range(2500,10001,500))
 assert times==spec.get('checkpoints',power['checkpoints'])
 add(L,'looks',times,C,sel)
 for k,z in zip([1,2,4,8],cells,strict=True):
  if z=='--':
   assert k not in spec['band_counts'] and (nm,k) not in F
   add(L,'untested K='+str(k),z,C,nm+' band_counts')
   continue
  j=F[nm,k];assert [x['matured_count'] for x in j['checkpoints']]==times
  add(L,'K='+str(k),int(z),s,nm+' / certified_streams',j['trajcert']['ever_certified'])
L='Sequential results and appendix'
def sy(n,k):return next(x for x in summary if x['scenario_name']==n and int(x['K'])==k)
for k,v in zip([1,2,4,8],['0.07962','0.05913','0.04976','0.04720']):
 for nm in ['Strong timing contrast power','Matched no-timing control']:
  rnd(L,'population upper',v if nm.startswith('Strong') else '0.07962',s,nm+' K='+str(k),sy(nm,k)['population_upper'])
u=[float(sy('Strong timing contrast power',k)['population_upper']) for k in [1,2]]
for i,v in enumerate([7.96,5.91]):ar('Abstract','upper %',v,s,'Strong timing K='+str(i+1)+' x100',100*u[i])
ar(L,'difference pp',2.049,s,'Strong timing K=1 minus K=2 x100',100*(u[0]-u[1]))
ar(L,'margin pp',1.09,s,'(0.07-U2)x100',100*(.07-u[1]))
valid=[x for x in summary if x['sensitivity_assumption_holds']=='true']
cert=[x for x in valid if x['population_upper'] and float(x['population_upper'])<=float(x['beta'])]
for title,v,z in [('conditions',32,len(summary)),('valid caps',29,len(valid)),('valid and certifiable',20,len(cert)),('also lower>=0.8',15,sum(float(x['power_cp_lower'])>=.8 for x in cert)),('min exclusions',1,min(int(x['coverage_exclusions']) for x in summary)),('max exclusions',6,max(int(x['coverage_exclusions']) for x in summary)),('false certificates',0,sum(int(x['false_certifications']) for x in summary))]:
 ar(L,title,v,s,title,z)
rnd(L,'one-sided upper','0.0295',s,'zero of 100, false_certification_cp_upper',summary[0]['false_certification_cp_upper'])
for field,v,n in [('ignorable_false_certifications',7,'Unsafe compatible law'),('ignorable_certified_streams',98,'Ignorable-delay valid regime'),('static_certified_streams',0,'Optional-stopping looks')]:
 add(L,field,v,s,n+' K=1',sy(n,1)[field])
for field,v in [('ever_certified_rate',15),('static_ever_certified_rate',71)]:
 ar(L,field,v,cp,'Low error-prevalence power K=1 n=500 x100',100*float(next(x[field] for x in looks if x['scenario_name']=='Low error-prevalence power' and x['K']=='1' and x['n_matured']=='500')))
for k in [1,2,4,8]:
 assert (T[names[3],str(k)]<=.02)==(k==1) and (float(gg(4,.02,.06,k)['tau'])<=.02)==(k<4)
add(L,'late-harm rho=.02','compatible floor K=1,2 and valid K=1',grid,'beta=.06 + terminal MI from prepared law')
L='Replay / Introduction / Abstract'
raw='data/raw/HITL-IoT/HITL-IoT_dataset.csv'
assert hashlib.sha256(P(raw).read_bytes()).hexdigest()==cfg['real_trajectory']['dataset']['sha256']
counts=collections.Counter()
with open(raw) as file:
 for a in csv.DictReader(file):
  rev=a['human_reviewed']=='True';attack=a['is_attack']=='True';dis=int(a['ml_prediction'])!=attack
  counts.update({'N':1,'reviewed':rev,'reviewed disagreement':rev and dis,'human disagreement':rev and int(a['human_decision'])!=attack,'attack':attack,'reviewed attack':rev and attack,'other attack':not rev and attack,'other attack disagreement':not rev and attack and dis})
for k,v in zip(counts,[127845,10227,279,1001,19177,1645,17532,1073]):
 ar(L,k,v,raw,'human_reviewed, is_attack vs ml_prediction or human_decision',counts[k])
p='data/raw/HITL-IoT/README.md'
assert '19,215' in P(p).read_text()
add(L,'documented attack',19215,p,'Attack Flows row')
rp,replay=table('real_trajectory_validation',True)
for horizon,row in [(15,'52.61 0.001045 0.001357 0.02342 0.02011 0.02728'),(30,'95.37 0.002012 0.002295 0.02635 0.02561 0.02728'),(60,'100.00 0.001136 0.001136 0.02728 0.02728 0.02728')]:
 a=next(x for x in replay if x['stratum_kind']=='pooled' and float(x['horizon_seconds'])==horizon and x['partition_name']=='8-band partition')
 sel=f'pooled H={horizon} K=8'
 add(L,'seconds',horizon,rp,sel,a['horizon_seconds'])
 for key,v in zip('resolved_fraction tau horizon_information risk_lower diagnostic_risk_lower diagnostic_risk_upper'.split(),row.split()):
  rnd(L,key,v,rp,sel+(' x100' if key=='resolved_fraction' else ''),float(a[key])*(100 if key=='resolved_fraction' else 1))
 if horizon==15:
  ar(L,'risk',.02728,rp,sel+' 279/10227',279/10227)
  ar(L,'gap pp',.39,rp,sel+' 100(theta_true-risk_lower)',100*(float(a['theta_true'])-float(a['risk_lower'])))
  rnd(L,'budget increment','0.00031',rp,sel,a['required_margin'])
 if horizon<60:ar(L,'observable share %',77.1 if horizon==15 else 87.7,rp,sel+' 100tau/horizon_information',100*float(a['tau'])/float(a['horizon_information']))
for x in replay:
 for pre,key in [('', 'oracle_containment'),('diagnostic_','diagnostic_containment')]:
  assert (float(x[pre+'risk_lower'])-1e-10<=float(x['theta_true'])<=float(x[pre+'risk_upper'])+1e-10)==(x[key]=='true')
for k,v in [('device',12),('expertise',3)]:ar(L,k,v,rp,k+' unique stratum_label',len({x['stratum_label'] for x in replay if x['stratum_kind']==k}))
for k,v in [('oracle_containment',8),('diagnostic_containment',72)]:ar(L,k,v,rp,'true rows',sum(x[k]=='true' for x in replay))
ar(L,'total',72,rp,'all',len(replay))
rnd(L,'maximum required_margin','0.00464',rp,'all',max(float(x['required_margin']) for x in replay))
L='Locality'
p,t=table('foreign_information_heterogeneity',True)
A=[js(x) for x in rec('foreign-information-negative-control')]
cycle=[1,2,3,4,11,5,6,12,10,9,13,14,7,8]
pairs=set((names.index(x['local_law_name'])+1,names.index(x['foreign_law_name'])+1) for x in A)
assert pairs==set(zip(cycle,cycle[1:]+cycle[:1]))
add(L,'law cycle',cycle,O+'foreign-information-negative-control/evaluations/records','local_law_name -> foreign_law_name, synthetic table numbering')
assert len(A)==280
for x in A:
 l=x['true_local'];a=l['resolved_harmful_mass'];b=l['resolved_correct_mass'];c=l['unresolved_mass']
 assert abs(x['risk_budget']-(a/(a+b)+a+c)/2)<1e-10
 assert min(abs(x['sensitivity_budget']-l['observed_timing_information']-d) for d in cfg['study_design']['oracle_offsets'])<1e-10
for d in cfg['study_design']['oracle_offsets']:add(L,'offset',d,C,'study_design.oracle_offsets')
for m,i,n in [('foreign_path',62,3),('naive_pooled',43,60)]:
 row=next(x for x in t if x['condition']==m and float(x['heterogeneity'])==1)
 sel=m+' level=1'
 add(L,'N',280,p,sel,row['cell_count'])
 add(L,'incompatible',i,p,sel,row['model_incompatible_cells'])
 add(L,'new errors',n,p,sel,row['erroneous_bound_cells'])
 B=[x for x in A if x[m]['hidden_mass_interval'] is not None]
 ar(L,'compatible',280-i,p,sel+' cell_count-incompatible',len(B))
 def new(x):
  a,b=x[m],x['true_local']
  return any(a[k] is v and b[k] is not v for k,v in [('contains_true_risk',False),('underestimates_true_risk',True),('false_certification',True)])
 assert sum(map(new,B))==n
 add(L,'no change',280,p,m+' level=0',next(x['no_change_cells'] for x in t if x['condition']==m and float(x['heterogeneity'])==0))
ar(L,'local misses',88,p,'level=0 containment_failures vs raw',sum(x['true_local']['contains_true_risk']==False for x in A))
L='Short streams'
p,t=table('anytime_coverage')
exact(L,C,'sequential.coverage',cfg['sequential']['coverage'])
assert len(cfg['study_design']['coverage_stress_cases'])==7
for spec in cfg['study_design']['coverage_stress_cases']:
 sel=spec['name'];x=next(x for x in t if x['stress_cell']==sel and x['method_name']=='TrajCert')
 exact(L,C,sel,{k:v for k,v in spec.items() if k in ['rho_offset','beta_offset','band_count']})
 add(L,'violations',int(sel.startswith(('High unresolvedness','Independent'))),p,sel+' TrajCert',x['ever_violations'])
 add(L,'certified',0,p,sel+' TrajCert',x['certified_streams'])
 assert float(x['clopper_pearson_upper_95'])<=.00946
 assert abs(tail(500,int(x['ever_violations'])+1,float(x['clopper_pearson_upper_95']))-.95)<1e-10
add(L,'upper limit ceiling','0.00946',p,'TrajCert max CP upper, ceiling at five places',max(float(x['clopper_pearson_upper_95']) for x in t if x['method_name']=='TrajCert'),'Verified derived arithmetic','conservative ceiling')
files=list(P(O+'anytime-coverage-stress/checkpoints').rglob('batch_*_result.json')); assert len(files)==3500
assert sum(js(f)['confidence_sequence_violations'] for f in files)==2
L='Numerical diagnostics'
p,t=table('implementation_validation_summary',True)
for k,v in [('Anytime Implementation Hand Cases',30),('Partition Coherence',54),('Strict Timing Gain',18),('Production Solver vs Independent Oracle',280)]:
 x=next(x for x in t if x['experiment_name']==k)
 assert x['case_count']==x['passed_count']
 add(L,k,v,p,'passed_count',x['passed_count'])
p,t=table('solver_oracle_validation')
assert sum(int(x['cell_count']) for x in t)==280 and not sum(int(x['state_mismatch_count']) for x in t)
e=max(float(x['max_abs_risk_upper_error']) for x in t)
assert e<4.62e-13
add(L,'strict upper limit','4.62e-13',p,'max_abs_risk_upper_error',e,'Verified derived arithmetic','strict upper limit')
exact(L,C,'numerics',{k:cfg['numerics'][k] for k in ['root_atol','identity_atol','comparison_guard','oracle_digits','oracle_bracket_width','outer_gap','outer_max_nodes','arbitrary_precision_bits']})
p,t=table('failure_boundaries')
for n,v,k in [(5000,'0.05403','risk_upper'),(10000,'0.04035','risk_upper'),(10000,'0.01669','optimizer_gap')]:
 x=next(x for x in t if x['axis']=='certification-sample-size' and int(x['level'])==n)
 rnd(L,k,v,p,'certification-sample-size '+str(n),x[k])
exact(L,C,'benchmark',cfg['benchmark'])
exact(L,C,'grids',{'scaling_bands':cfg['grids']['scaling_bands']})
p,t=table('computational_scaling')
for fn,v in [(min,'0.250'),(max,'0.292')]:
 rnd(L,'population ms',v,p,fn.__name__+' population_median_runtime_ms',fn(float(x['population_median_runtime_ms']) for x in t))
for k,m,q in [(8,.664,.056),(128,6.002,.110)]:
 x=next(x for x in t if int(x['K'])==k)
 for field,v in [('outer_median_runtime_ms',m),('outer_iqr_runtime_ms',q)]:
  ar(L,field+' to s','0.110' if v==.11 else v,p,'K='+str(k)+' divide by 1000',float(x[field])/1000)
p=next(P('outputs/provenance').glob('execution-83*'));j=js(p)
for k,v in [('processor','AMD Ryzen 5 7600'),('logical_cpus',1)]:
 assert str(v) in str(j[k])
 add(L,k,v,p,k)
assert all(x['threads']==1 for x in j['thread_pools'])
add(L,'BLAS threads',1,p,'thread_pools[*].threads')
for k,v in [('python_version','3.13.12'),('platform','WSL2')]:
 assert v in j['environment'][k]
 add(L,k,v,p,'environment.'+k)
for k,v in [('numpy','2.5.2'),('scipy','1.17.1'),('python-flint','0.9.0')]:
 add(L,k,v,p,'environment.dependencies',next(x['version'] for x in j['environment']['dependencies'] if x['name']==k))
p='8c25990:MANUSCRIPT_CAMPAIGN_REPORT.md'
t=git(p).splitlines()
assert '120 randomized count vectors' in t[56] and 'six directional checks' in t[56]
add(L,'raw endpoints bitwise',120,p,'L57 aggregate only')
add(L,'directional checks',6,p,'L57 aggregate only')
p2='tests/unit/inference/test_projection.py'
assert all(x in P(p2).read_text() for x in ['_ORACLE_GRID = 21','_ORACLE_CANDIDATES = 8','_LOOSE_GAP = 5e-3','_NODE_BUDGET = 400'])
exact(L,p2,'L450–461 and test_proven_upper_dominates_independent_feasible_oracle',dict(bands='1 and 2',grid='21 x 21',refinements=8,target=.005,nodes=400))
for field,v in [('min gap',.00387),('max gap',.11063)]:
 flag(L,field,v,p,'L57 no per-projection records')
L='Fixed counts'
assert '8 of 24 comparisons, the direct check in 11 and their union in 12' in t[16]
for k,v in [('settings',24),('search',8),('direct',11),('union',12)]:add(L,k,v,p,'L17 aggregate only')
for k,v,w in [('both',7,8+11-12),('direct only',4,12-8),('search only',1,12-11),('neither',12,24-12)]:ar(L,k,v,p,'L17 inclusion-exclusion',w)
p='paper/scripts/fixed_count_checks.py'
exact(L,p,'compare, main and threshold_margin',dict(rho=.08,beta=.09,delta=.05,n='5000 20000 50000',K='1 2 4 8',bits=128,node_limit=20000,symmetric_counts='40000 40000 20000',symmetric_beta=.55,symmetric_rho=0))
for field,v in [('symmetric margin',.01352),('symmetric upper',.60703),('direct only cells','endpoint 20000 and 50000, node limit'),('search only cell','K4 strong 5000'),('all empirical splits interior and rate guard passed',24)]:flag(L,field,v,p,'inputs and assertions only, stdout absent')
L='Information rates'
p='6a47fb8:MANUSCRIPT_CAMPAIGN_REPORT.md'
r=git(p).splitlines()[37]
for i,(v,n,m) in enumerate(zip(['.00083','.01035','.01434','.01536',None,None,None],[3614,289,209,195,1141,525,458],[3600,290,210,195,1140,530,460])):
 sel='L38 β='+('0.09' if i<4 else '0.07')+' K='+str([1,2,4,8,2,4,8][i])+' summary only'
 assert f'{n:,}' in r
 if v:
  assert v in r and abs(math.log(20)/n-float(v))<.00005
  add(L,'rate',float(v),p,sel)
 assert abs(n-m)<=max(5,.01*n)
 add(L,'approx. cost',m,p,sel,n,'Valid rounding match' if m!=n else 'Exact match','approximation within 5 or 1%')
 ledger[-1][7]=m
add(L,'zero endpoint rate',0,s,'Endpoint-uncertifiable budget K=1 U>beta by Theorem 5.3')
exact(L,'paper/scripts/information_rates.py','information_rate, convex_divergence',dict(grid=241,cutoff=.60,feasibility_tolerance=1e-9))
add(L,'positive cases grid minimum','beta',p,'L38 summary only, code returns grid minimizer')
for beta in [.07,.09]:
 v=-.014*math.log(beta)-.784*math.log(1-beta)
 assert v<.108
 add(L,'cross entropy upper cutoff','0.108',C,'strong_timing_late, beta='+str(beta),v,'Verified derived arithmetic','strict upper limit')
v=.784*math.log(.784/.4)+.216*math.log(.216/.6)
assert v>.306
add(L,'binary KL lower bound','0.306',C,'strong_timing_late, risk >=.60',v,'Verified derived arithmetic','strict lower limit')
ar(L,'resolved non-harm',.784,C,'strong_timing_late',(1-.02)*(1-.20))
ar(L,'resolved harm',.014,C,'strong_timing_late',.02*(1-.30))
ar('Symmetric example','risk',.5,'sections/inference.tex','a/(a+b) when rho=0',.4/(.4+.4))
assert h(.55)-.8*math.log(2)-.2*h(.75)>0
for row in ledger:
 if row[-1]=='strict lower limit':row[7]=row[3]
for row in ledger:
 if row[8]=='Verified derived arithmetic' and row[-1] in ('strict upper limit','conservative ceiling'):row[7]=row[3]
prior=list(csv.reader((D/'numerical_claims_audit.csv').open()))[1:]
assert len(prior)==len(ledger)
for u,v in zip(prior,ledger):
 if v[8]=='Unverifiable':
  # Historical flags now have final dispositions backed by the separate proof record.
  assert list(map(str,v[:6]))==u[:6] and 'seven_gaps.md' in u[9]
  assert u[8] in {'Removed precision','Removed output','Removed attribution','Independent mathematical verification'}
  v[6:]=u[6:]
 else:assert list(map(str,v))==u,(u,v)
print(len(ledger),collections.Counter(x[8] for x in ledger))

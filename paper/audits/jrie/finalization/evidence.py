from pathlib import Path as P
import csv,collections,math,json,re,hashlib
d=P(__file__).parent
def rows(name):return list(csv.DictReader(open('../results/project_summary/tables/'+name+'.csv')))
a=rows('supplementary/real_trajectory_validation')
assert len(a)==72
print(collections.Counter(v['stratum_kind'] for v in a))
for t in [15,30,60]:
 x=next(v for v in a if v['partition_name']=='8-band partition' and v['stratum_kind']=='pooled' and float(v['horizon_seconds'])==t)
 rate=float(x['theta_true']);floor=float(x['risk_lower']);rel=100*(rate-floor)/rate
 share=100*float(x['tau'])/float(x['horizon_information'])
 print(t,'seconds',rate,floor,'pp',100*(rate-floor),'relative %',rel,'share %',share,'gap',x['required_margin'])
 assert math.isclose(rate,279/10227) and round(share,1)=={15:77.1,30:87.7,60:100}[t]
 if t==15:assert round(rel)==14 and round(100*(rate-floor),2)==.39
 if t==60:assert float(x['resolved_fraction'])==1
v=rows('main/certification_power_summary');cp=rows('main/certification_power')
w=next(x for x in v if x['scenario_name']=='Optional-stopping looks')
assert [w[k] for k in ('K','rho','beta','horizon','certified_streams','static_certified_streams')]==['1','0.02','0.065','10000','0','0']
looks=[int(x['n_matured']) for x in cp if x['scenario_name']==w['scenario_name']]
assert sorted(looks)==list(range(250,2001,250))+list(range(2500,10001,500))
print(w['law_name'],sorted(looks))
u=next(x for x in v if x['scenario_name']=='Unsafe compatible law' and x['K']=='1')
assert [u[k] for k in ('independent_streams','horizon','ignorable_false_certifications','comparator_assumption_valid','beta','true_theta')]==['100','20000','7','false','0.04','0.05']
print(u)
p=d.parent/'numerical_claims_audit.csv'
for row in csv.DictReader(p.open()):
 if row['status']=='Unverifiable':print(row['claim_id'],row['quantity_or_type'],row['reported'])
print('Ledger SHA-256',hashlib.sha256(p.read_bytes()).hexdigest())

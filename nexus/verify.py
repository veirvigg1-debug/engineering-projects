import csv,json,math
from pathlib import Path
p=Path(__file__).parent
r=json.loads((p/'results.json').read_text());rows=list(csv.DictReader((p/'hourly_dispatch.csv').open())); sweep=list(csv.DictReader((p/'design_sweep.csv').open()))
assert len(rows)==1008 and len(sweep)==r['cases']
err={k:0.0 for k in ['water','electrical','thermal','battery','production','annual_cost']}
for sc in r['best']['cases']:
 a=[x for x in rows if x['scenario']==sc['scenario']]; tank=heat=batt=0; production=demand=cost=0
 for x in a:
  def f(k):return float(x[k])
  err['water']=max(err['water'],abs(f('feed')+tank-f('effluent')-f('reused')-f('tank')-f('spill')),abs(f('water')+f('reused')-f('waterDemand')))
  err['electrical']=max(err['electrical'],abs(f('pv')+f('grid')+f('discharge')-f('load')-f('charge')-f('curtailed')))
  err['thermal']=max(err['thermal'],abs(heat+f('heatAvailable')-f('heatRecovered')-f('heatSpill')-f('heat')),abs(f('gas')+f('heatRecovered')-f('heatDemand')))
  err['battery']=max(err['battery'],abs(batt+.94*f('charge')-f('discharge')/.94-f('battery')))
  tank,heat,batt=f('tank'),f('heat'),f('battery');production+=f('production');demand+=f('target')
  assert 0<=batt<=sc['d']['battery']+1e-8
 err['production']=max(err['production'],abs(100*production/demand-sc['service']))
 assert abs(sum(float(x['water']) for x in a)*330/7-sc['annualFresh'])<1e-6
 # annual cost is checked against sums of components recorded by Node, not a field prediction
 err['annual_cost']=max(err['annual_cost'],abs(sc['annualCost']-(sc['variable']*330/7+sc['capex']*.185+(sc['d']['ro']*500*1000/(24*22)*12 if sc['d']['ro'] else 0))))
assert max(err.values())<1e-6,err
out={'independent_hourly_rows':len(rows),'sweep_rows':len(sweep),'max_residuals':err}
(p/'verification.json').write_text(json.dumps(out,indent=2));print(out)

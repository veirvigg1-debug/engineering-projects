"""Independent salt/water and pressure check on all design-scenario rows."""
from pathlib import Path
import csv, json, math
p=Path(__file__).parent
rows=list(csv.DictReader((p/'design_sweep.csv').open()))
water=max(abs(float(x['q'])-float(x['product'])-float(x['reject'])) for x in rows)
salt=max(abs(float(x['q'])*float(x['c'])-float(x['product'])*float(x['cp'])-float(x['reject'])*float(x['cb']))/1000 for x in rows)
assert water<1e-8 and salt<1e-8
summary=json.loads((p/'results.json').read_text())
# Independent direct stage mass-balance formulation from nominal best design.
x=summary['best']['nominal'];Q=500; C=3000; r=.65; J=25
# solve coupled salt mass balance and average-concentration permeation with SciPy
from scipy.optimize import root
def eq(v):
 cp,cb=v
 return [Q*C-Q*r*cp-Q*(1-r)*cb, J*cp-.23*((C+cb)/2-cp)]
sol=root(eq,[50,8500]);assert sol.success
cp,cb=sol.x;pressure=J/2.8552+.85*((C+cb)/2-cp)/1000+1
assert abs(cp-x['product']['c'])<1e-8 and abs(pressure-x['maxPressure'])<1e-8
# Independent field arithmetic using public IWC pilot, not calibration/validation:
# reported stable 15 gpm permeate @ 40% recovery.
field={'permeate_gpm_reported':15,'recovery_reported':.4,'implied_feed_gpm':15/.4,'implied_reject_gpm':15/.4-15,'average_first_pass_TDS_mg_L_reported':554,'average_second_pass_TDS_mg_L_reported':14}
out={'rows':len(rows),'water_balance_max_m3_d':water,'salt_balance_max_kg_d':salt,'independent_root_solve_cp':float(cp),'independent_pressure_bar':float(pressure),'field_context':field}
(p/'verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

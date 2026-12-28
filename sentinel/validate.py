"""Independent SciPy validation of JS RK4 against published CSTR case."""
import json, math, csv
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from pathlib import Path
p=Path(__file__).parent
r=json.loads((p/'results.json').read_text())
def fun(t,x,tc):
    C,T=x
    reaction=7.2e10*math.exp(-8750/T)*C
    return [1-C-reaction,350-T+50000/239*reaction+50000/(100*239)*(tc-T)]
z=root(lambda x:fun(0,x,270),[.989,296.6])
assert z.success
ts=np.array([x['t'] for x in r['trajectory']])
js=np.array([[x['C'],x['T']] for x in r['trajectory']])
sol=solve_ivp(lambda t,x:fun(t,x,290),(0,5),[.87725294608097,324.475443431599],t_eval=ts,method='DOP853',rtol=1e-12,atol=1e-13)
err=np.abs(sol.y.T-js).max(axis=0)
assert err[0]<1e-6 and err[1]<1e-4
assert abs(z.x[0]-.989)<.0001 and abs(z.x[1]-296.6)<.1
v={'reference_steady_C':float(z.x[0]),'reference_steady_T':float(z.x[1]),'published_rounded_C':.989,'published_rounded_T':296.6,'max_abs_C_error':float(err[0]),'max_abs_T_error_K':float(err[1]),'sample_count':len(ts),'reference_solver':'SciPy DOP853 (rtol 1e-12, atol 1e-13)','js_solver':'RK4 step 0.01 model min','source':'https://gekko.apmonitor.com/prism/uploads/Projects/cache_nonlinear_models_2008.pdf'}
(p/'validation.json').write_text(json.dumps(v,indent=2))
with (p/'benchmark.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['time_model_min','js_C_mol_L','js_T_K','scipy_C_mol_L','scipy_T_K']);w.writerows(np.column_stack([ts,js,sol.y.T]))
print(json.dumps(v,indent=2));print(r['comparison'])

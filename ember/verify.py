"""Independent Python implementation of the discrete heat/energy balance."""
import json, math
from pathlib import Path
def run(p,dt=10):
    n=12
    C=p['mass']*.9/n
    cap=p['flow']*1.005
    effectiveness=-math.expm1(-p['mass']*.00032/n/cap)
    temps=[p['ambient']]*n
    energy_in=energy_out=qualified=loss=0.0
    for phase,hours in [('Charge',p['charge']),('Hold',p['hold']),('Discharge',p['discharge'])]:
        steps=round(hours*3600/dt)
        for _ in range(steps):
            air=p['hot'] if phase=='Charge' else p['ambient']
            q=[0.0]*n
            if phase!='Hold':
                initial=air
                for k in (range(n) if phase=='Charge' else range(n-1,-1,-1)):
                    transfer=cap*effectiveness*(air-temps[k])
                    air-=transfer/cap
                    q[k]=transfer
                energy=cap*(initial-air)*dt/3600
                if phase=='Charge': energy_in+=energy
                else:
                    energy_out-=energy
                    if air>=p['threshold']: qualified-=energy
            delta=[p['loss']/1000/n*(T-p['ambient']) for T in temps]
            loss+=sum(delta)*dt/3600
            temps=[T+dt*(qk-lk)/C for T,qk,lk in zip(temps,q,delta)]
    stored=sum(C*(T-p['ambient'])/3600 for T in temps)
    return dict(inE=energy_in,outE=energy_out,use=qualified,loss=loss,stored=stored,residual=energy_in-energy_out-loss-stored)
path=Path(__file__).parent
ref=json.loads((path/'results.json').read_text())
py=run(ref['input'])
err=max(abs(py[k]-ref['nominal'][k]) for k in ('inE','outE','use','loss','stored'))
assert err < 1e-8 and abs(py['residual'])<1e-8
# Hold-only analytic lumped benchmark, exact exponential decay.
p=ref['input']; C=p['mass']*.9; rate=p['loss']/1000/C; t=7200; exact=100*math.exp(-rate*t); numerical=100*(1-10*rate)**720
rel=abs(numerical-exact)/exact*100
fine=run(p,2)
report={'python_javascript_max_difference_kWh':err,'energy_balance_residual_kWh':abs(py['residual']),'hold_analytic_relative_error_percent':rel,'useful_energy_dt10_kWh':py['use'],'useful_energy_dt2_kWh':fine['use'],'time_step_relative_difference_percent':abs(fine['use']-py['use'])/fine['use']*100}
(path/'verification.json').write_text(json.dumps(report,indent=2))
print(report)

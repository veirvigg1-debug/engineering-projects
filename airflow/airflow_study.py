"""New, illustrative airflow analysis; NOT a recovered Aspen Plus execution.

Run with Python 3, numpy, scipy and matplotlib. Four horizontal parallel round
ducts connect one ideal supply plenum to equal-pressure discharge reservoirs.
All geometry, flow, properties and loss coefficients are explicitly assumed.
"""
from pathlib import Path
import csv
import itertools
import json
import math
import numpy as np
from scipy.optimize import brentq, least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RHO = 1.204                 # kg/m3, assumed air density
MU = 1.81e-5                # Pa s, assumed dynamic viscosity
ROUGHNESS = 0.00015         # m, assumed absolute roughness
LENGTHS = np.array([5., 10., 15., 20.])
MINOR_K = 1.5               # dimensionless per branch, assumed lumped losses
TOTAL_Q = 0.12              # m3/s, prescribed total volume flow
BASE_D = np.full(4, 0.125)  # m
DIAMETERS = [0.100, 0.125, 0.150, 0.175]  # m, discrete illustrative choices


def friction(re, diameter):
    """Darcy friction factor; Colebrook turbulent branch plus laminar blend.

    Transition is an illustrative linear interpolation, not a design standard.
    Reported network solutions are checked to remain above Re=4000.
    """
    if re <= 0:
        return 0.0
    if re < 2300:
        return 64/re

    def colebrook(reynolds):
        y = 7.0
        for _ in range(60):
            new = -2*math.log10(ROUGHNESS/(3.7*diameter) + 2.51*y/reynolds)
            if abs(new-y) < 1e-12:
                return 1/new**2
            y = new
        raise RuntimeError('Colebrook iteration did not converge')

    if re >= 4000:
        return colebrook(re)
    weight = (re-2300)/1700
    return (1-weight)*(64/re) + weight*colebrook(4000)


def branch_loss(q, length, diameter):
    if q <= 0:
        return 0.0
    velocity = q/(math.pi*diameter**2/4)
    re = RHO*velocity*diameter/MU
    f = friction(re,diameter)
    return (f*length/diameter+MINOR_K)*RHO*velocity**2/2


def flow_for_pressure(pressure, length, diameter):
    if pressure <= 0:
        return 0.0
    upper = TOTAL_Q
    while branch_loss(upper,length,diameter) < pressure:
        upper *= 2
    return brentq(lambda q: branch_loss(q,length,diameter)-pressure,
                  0, upper, xtol=1e-13)


def solve_network(diameters, lengths=LENGTHS):
    diameters=np.asarray(diameters,float)
    lengths=np.asarray(lengths,float)
    def flows(pressure):
        return np.array([flow_for_pressure(pressure,l,d)
                         for l,d in zip(lengths,diameters)])
    upper=max(branch_loss(TOTAL_Q,l,d) for l,d in zip(lengths,diameters))
    pressure=brentq(lambda p: sum(flows(p))-TOTAL_Q,0,upper,xtol=1e-10)
    q=flows(pressure)
    losses=np.array([branch_loss(v,l,d) for v,l,d in zip(q,lengths,diameters)])
    re=4*RHO*q/(math.pi*MU*diameters)
    imbalance=100*max(abs(q/(TOTAL_Q/4)-1))
    return dict(diameters_m=diameters.tolist(),flow_m3_s=q.tolist(),
                pressure_Pa=float(pressure),max_flow_deviation_pct=float(imbalance),
                mass_balance_residual_m3_s=float(abs(sum(q)-TOTAL_Q)),
                pressure_residual_Pa=float(max(abs(losses-pressure))),
                minimum_Re=float(min(re)))


def independent_solve(diameters):
    """Solve all branch flows simultaneously, without pressure inversion."""
    def residual(logq):
        q=np.exp(logq)
        p=np.array([branch_loss(v,l,d) for v,l,d in zip(q,LENGTHS,diameters)])
        return np.r_[(p[1:]-p[0])/100, (sum(q)-TOTAL_Q)/TOTAL_Q]
    out=least_squares(residual,np.log(np.full(4,TOTAL_Q/4)),
                      xtol=1e-13,ftol=1e-13,gtol=1e-13,max_nfev=1000)
    if not out.success or max(abs(residual(out.x))) > 1e-8:
        raise AssertionError('Independent simultaneous solver failed')
    return np.exp(out.x)


def write_csv(path, rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def main():
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'figures').mkdir(exist_ok=True)
    baseline=solve_network(BASE_D)
    results=[]
    all_solutions=[]
    for n,d in enumerate(itertools.product(DIAMETERS,repeat=4),1):
        r=solve_network(d);all_solutions.append(r)
        row=dict(case=n)
        for i in range(4):
            row[f'D{i+1}_m']=d[i];row[f'Q{i+1}_m3_s']=r['flow_m3_s'][i]
        row.update(pressure_Pa=r['pressure_Pa'],max_flow_deviation_pct=r['max_flow_deviation_pct'],
                   mass_balance_residual_m3_s=r['mass_balance_residual_m3_s'],
                   pressure_residual_Pa=r['pressure_residual_Pa'],minimum_Re=r['minimum_Re'])
        results.append(row)
    # Balance is the sole objective; no claim of cost or energy optimality.
    best=min(all_solutions,key=lambda r:(r['max_flow_deviation_pct'],r['pressure_Pa']))
    max_flow_disagreement=0.0
    for r in [baseline,best]:
        q2=independent_solve(r['diameters_m'])
        err=max(abs(q2-np.array(r['flow_m3_s'])))
        assert err < 1e-8
        max_flow_disagreement=max(max_flow_disagreement,float(err))
    # Symmetric ducts must share the flow equally.
    symmetric=solve_network(BASE_D,np.full(4,10.))
    assert np.allclose(symmetric['flow_m3_s'],TOTAL_Q/4,atol=1e-10)
    # Each reported solution must satisfy conservation and common pressure.
    for r in [baseline]+all_solutions:
        assert r['mass_balance_residual_m3_s'] < 1e-9
        assert r['pressure_residual_Pa'] < 1e-6
        assert r['minimum_Re'] >= 4000
    # A longer duct at prescribed flow must lose more pressure.
    assert branch_loss(.03,20,.125) > branch_loss(.03,5,.125)
    assert branch_loss(.03,10,.100) > branch_loss(.03,10,.175)
    assumptions=dict(density_kg_m3=RHO,dynamic_viscosity_Pa_s=MU,
                     roughness_m=ROUGHNESS,lengths_m=LENGTHS.tolist(),
                     minor_loss_K=MINOR_K,total_flow_m3_s=TOTAL_Q,
                     baseline_diameters_m=BASE_D.tolist(),candidate_diameters_m=DIAMETERS)
    summary=dict(study_type='New illustrative Python analysis, not an Aspen Plus execution',
                 baseline=baseline,best_balance_among_256=best,
                 relative_imbalance_reduction_pct=100*(1-best['max_flow_deviation_pct']/baseline['max_flow_deviation_pct']),
                 verification=dict(cases_checked=256,
                      max_mass_residual_m3_s=max(r['mass_balance_residual_m3_s'] for r in all_solutions),
                      max_pressure_residual_Pa=max(r['pressure_residual_Pa'] for r in all_solutions),
                      independent_solver_max_flow_difference_m3_s=max_flow_disagreement,
                      minimum_Re_all_cases=min(r['minimum_Re'] for r in all_solutions)))
    (ROOT/'results'/'assumptions.json').write_text(json.dumps(assumptions,indent=2))
    (ROOT/'results'/'summary.json').write_text(json.dumps(summary,indent=2))
    write_csv(ROOT/'results'/'diameter_screen_256_cases.csv',results)
    detail=[]
    for label,r in [('Baseline',baseline),('Best balance',best)]:
        for i in range(4):
            detail.append(dict(configuration=label,branch=i+1,length_m=LENGTHS[i],
                               diameter_m=r['diameters_m'][i],flow_m3_s=r['flow_m3_s'][i],
                               pressure_drop_Pa=r['pressure_Pa']))
    write_csv(ROOT/'results'/'baseline_and_selected_branches.csv',detail)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
                         'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    x=np.arange(4)
    axes[0].bar(x-.18,np.array(baseline['flow_m3_s'])*1000,.36,label='125 mm baseline',color='#183047')
    axes[0].bar(x+.18,np.array(best['flow_m3_s'])*1000,.36,label='Selected diameters',color='#087f83')
    axes[0].axhline(TOTAL_Q/4*1000,color='gray',ls='--',label='Equal-flow target')
    axes[0].set_xticks(x,[f'Branch {i+1}' for i in range(4)])
    axes[0].set(ylabel='Airflow (L/s)',title='Predicted branch flow distribution')
    axes[0].legend(frameon=False,fontsize=8)
    axes[1].scatter([r['pressure_Pa'] for r in all_solutions],
                    [r['max_flow_deviation_pct'] for r in all_solutions],s=15,alpha=.5,color='#183047')
    axes[1].scatter([best['pressure_Pa']],[best['max_flow_deviation_pct']],s=65,color='#087f83',label='Best balance')
    axes[1].set(xlabel='Common branch pressure loss (Pa)',ylabel='Maximum deviation from equal flow (%)',
                title='256 assumed diameter configurations')
    axes[1].legend(frameon=False)
    fig.savefig(ROOT/'figures'/'airflow_results.png',dpi=220);plt.close(fig)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()

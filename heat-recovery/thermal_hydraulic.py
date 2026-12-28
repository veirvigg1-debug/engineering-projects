"""Concept screening based on original 1 m counterflow module. Assumed U,
straight-segment friction only. No fittings, fabrication or pressure rating."""
import pathlib, csv, json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).resolve().parent
Di,Do,Dj=.0221,.0254,.0525
rho,mu,cp=998.,.001,4180.
mh,mc=1.,1.2; Ch=mh*cp; Cc=mc*cp; Cr=Ch/Cc; rough=1.5e-6
eta=.65; hours=4000; electricity=.12; fuel=.05; boiler_eff=.85
def friction(m,A,D,L):
    v=m/(rho*A); Re=rho*v*D/mu
    f=64/Re if Re<2300 else .25/math.log10(rough/(3.7*D)+5.74/Re**.9)**2
    return f*L/D*rho*v*v/2, Re,v
def calculate(L,U):
    A=math.pi*Do*L; ntu=U*A/Ch; e=(1-math.exp(-ntu*(1-Cr)))/(1-Cr*math.exp(-ntu*(1-Cr)))
    Q=e*Ch*60
    dph,reh,vh=friction(mh,math.pi*Di**2/4,Di,L)
    dpc,rec,vc=friction(mc,math.pi*(Dj**2-Do**2)/4,Dj-Do,L)
    p=(mh/rho*dph+mc/rho*dpc)/eta
    gross=Q/1000*hours/boiler_eff*fuel; cost=p/1000*hours*electricity
    return dict(length_m=L,U_W_m2_K=U,area_m2=A,heat_recovered_kW=Q/1000,hot_outlet_C=80-Q/Ch,cold_outlet_C=20+Q/Cc,hot_pressure_drop_kPa=dph/1000,cold_pressure_drop_kPa=dpc/1000,pump_electric_kW=p/1000,gross_savings_USD_per_year=gross,pump_electric_USD_per_year=cost,net_energy_savings_USD_per_year=gross-cost,hot_Re=reh,cold_Re=rec,hot_velocity_m_s=vh,cold_velocity_m_s=vc)
rows=[calculate(L,U) for U in (600,800,1000,1200) for L in range(1,91)]
target_L=4180/(1000*math.pi*Do)
baseline=calculate(target_L,1000)
assert abs(baseline['heat_recovered_kW']-130.69440345799563)<1e-8
assert abs(mh*cp*(80-baseline['hot_outlet_C'])-mc*cp*(baseline['cold_outlet_C']-20))<1e-8
with open(P/'length_U_screen.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader();w.writerows(rows)
(P/'summary.json').write_text(json.dumps(dict(screened_cases=len(rows),target=baseline,one_metre=calculate(1,1000),assumptions=dict(roughness_m=rough,pump_efficiency=eta,hours_per_year=hours,electricity_per_kWh=electricity,fuel_per_kWh=fuel,boiler_efficiency=boiler_eff),scope='Concept constant-U screen; excludes fittings, pump curves, capital cost, fouling, and lifecycle economics. Annulus hydraulic-diameter friction approximation.'),indent=2))
fig,ax=plt.subplots(1,2,figsize=(10.5,4),layout='constrained')
for U in (600,800,1000,1200):
    rr=[r for r in rows if r['U_W_m2_K']==U]; ax[0].plot([r['length_m'] for r in rr],[r['heat_recovered_kW'] for r in rr],label=f'U={U}')
ax[0].axhline(baseline['heat_recovered_kW'],color='gray',ls='--',lw=1);ax[0].scatter([target_L],[baseline['heat_recovered_kW']],s=40,color='black',zorder=5)
ax[0].set(xlabel='Active tube length (m)',ylabel='Recovered heat (kW)',title='Heat recovery vs size and assumed U');ax[0].legend(title='W/(m² K)',fontsize=8)
rr=[r for r in rows if r['U_W_m2_K']==1000]
ax[1].plot([r['length_m'] for r in rr],[r['hot_pressure_drop_kPa'] for r in rr],label='Hot tube')
ax[1].plot([r['length_m'] for r in rr],[r['cold_pressure_drop_kPa'] for r in rr],label='Cold annulus')
ax[1].axvline(target_L,color='gray',ls='--',lw=1);ax[1].set(xlabel='Active tube length (m)',ylabel='Straight-run pressure loss (kPa)',title='Hydraulic cost of added area');ax[1].legend()
for a in ax:a.grid(alpha=.2)
fig.suptitle('Counterflow heat-recovery module | Conceptual sizing trade study',fontsize=14,fontweight='bold');fig.savefig(P/'sizing_trade_study.png',dpi=180)
print(json.dumps(baseline,indent=2))

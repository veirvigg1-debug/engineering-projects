"""Reproducible hypothetical CSTR study. SI units; time in seconds; temperatures K."""
from pathlib import Path
import csv,json,math
import numpy as np
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'parameters.json').read_text())
# Couple jacket coolant inventory to the CAD annular dimensions.
P['jacket_volume_m3']=math.pi*((P['jacket_ID_mm']/2000)**2-((P['vessel_ID_mm']/2+P['vessel_wall_mm'])/1000)**2)*P['jacket_height_mm']/1000
SCENARIOS=['Feed concentration +30%','Coolant inlet +10 K','Feed temperature +5 K','Cooling interruption','Coolant inlet +20 K','Setpoint +3 K']
def conditions(t,scenario):
 a=P['feed_A_mol_m3'];tf=P['feed_temperature_K'];tc=P['coolant_inlet_K'];sp=P['setpoint_K'];available=True
 if t>=P['event_s']:
  if scenario==SCENARIOS[0]:a*=1.3
  elif scenario==SCENARIOS[1]:tc+=10
  elif scenario==SCENARIOS[2]:tf+=5
  elif scenario==SCENARIOS[3] and t<P['outage_end_s']:available=False
  elif scenario==SCENARIOS[4]:tc+=20
  elif scenario==SCENARIOS[5]:sp+=3
 return a,tf,tc,sp,available

def rate_constant(T):return P['k_ref_s_1']*math.exp(P['activation_energy_J_mol']/P['gas_constant_J_mol_K']*(1/P['reference_temperature_K']-1/T))
def rhs(y,u,cond):
 ca,cb,T,Tj=y;af,tf,tc,sp,available=cond
 v=P['reactor_volume_m3'];rho=P['density_kg_m3'];cp=P['cp_J_kg_K'];f=P['feed_flow_m3_s'];r=rate_constant(T)*ca
 reaction=P['heat_release_J_mol']*v*r
 qj=P['UA_W_K']*(T-Tj)
 actual=u if available else 0.0
 return np.array([f/v*(af-ca)-r,f/v*(P['feed_B_mol_m3']-cb)+r,(rho*cp*f*(tf-T)+reaction-qj)/(rho*cp*v),(actual*cp*(tc-Tj)+qj)/(rho*cp*P['jacket_volume_m3'])])

def initial():
 T=P['setpoint_K'];tau=P['reactor_volume_m3']/P['feed_flow_m3_s'];ca=P['feed_A_mol_m3']/(1+tau*rate_constant(T));cb=P['feed_A_mol_m3']-ca
 q=P['heat_release_J_mol']*P['reactor_volume_m3']*rate_constant(T)*ca
 Tj=T-q/P['UA_W_K'];u=q/(P['cp_J_kg_K']*(Tj-P['coolant_inlet_K']))
 assert 0<u<P['coolant_flow_max_kg_s']
 return np.array([ca,cb,T,Tj]),u

def simulate(scenario,mode='PI',kp=.06,ti=180.,dt=None):
 dt=P['controller_sample_s'] if dt is None else dt
 n=round(P['duration_s']/dt);y,bias=initial();integral=0.;records=[]
 for j in range(n+1):
  t=j*dt;cond=conditions(t,scenario);af,tf,tc,sp,available=cond;e=y[2]-sp
  raw=bias+kp*e+integral;u=float(np.clip(raw,P['coolant_flow_min_kg_s'],P['coolant_flow_max_kg_s'])) if mode=='PI' else bias
  reaction=P['heat_release_J_mol']*P['reactor_volume_m3']*rate_constant(y[2])*y[0];qj=P['UA_W_K']*(y[2]-y[3])
  records.append([t,*y,sp,u,u if available else 0.,reaction/1000,qj/1000,af,tf,tc])
  if j==n:break
  # Freeze integral when the requested correction would drive farther beyond a command limit.
  if mode=='PI' and not ((raw>=P['coolant_flow_max_kg_s'] and e>0) or (raw<=P['coolant_flow_min_kg_s'] and e<0)):
   integral+=kp/ti*e*dt
  k1=rhs(y,u,cond);k2=rhs(y+dt*k1/2,u,cond);k3=rhs(y+dt*k2/2,u,cond);k4=rhs(y+dt*k3,u,cond);y=y+dt*(k1+2*k2+2*k3+k4)/6
 out=np.array(records)
 assert np.isfinite(out).all() and np.min(out[:,1:3])>=-1e-7
 return out
HEADERS=['time_s','A_mol_m3','B_mol_m3','reactor_K','jacket_K','target_K','coolant_command_kg_s','actual_coolant_kg_s','reaction_heat_kW','heat_to_jacket_kW','feed_A_mol_m3','feed_K','coolant_inlet_K']
def metrics(a,scenario,mode):
 start=P['outage_end_s'] if scenario==SCENARIOS[3] else P['event_s'];t=a[:,0];e=np.abs(a[:,3]-a[:,5]);post=t>=P['event_s'];recover=t>=start
 bad=np.flatnonzero(recover&(e>.5));recovery=None
 first=np.flatnonzero(recover)
 if not len(bad):recovery=0.
 elif bad[-1]+1<len(t):recovery=float(t[bad[-1]+1]-start)
 return {'scenario':scenario,'controller':mode,'post_event_IAE_K_s':float(np.trapezoid(e[post],t[post])),'peak_reactor_C':float(np.max(a[:,3])-273.15),'peak_target_error_K':float(np.max(e[post])),'recovery_to_0_5K_s':recovery,'final_reactor_C':float(a[-1,3]-273.15),'final_A_mol_m3':float(a[-1,1]),'final_B_mol_m3':float(a[-1,2]),'max_coolant_command_kg_s':float(np.max(a[:,6]))}

def run_study():
 (ROOT/'results').mkdir(exist_ok=True)
 candidates=[]
 for kp in [.01,.03,.06,.12]:
  for ti in [60.,180.,360.,720.]:
   score=np.mean([metrics(simulate(s,'PI',kp,ti),s,'PI')['post_event_IAE_K_s'] for s in SCENARIOS[:3]])
   candidates.append({'Kp_kg_s_K':kp,'Ti_s':ti,'mean_IAE_K_s':float(score)})
 best=min(candidates,key=lambda r:r['mean_IAE_K_s']);(ROOT/'results/selected_tuning.json').write_text(json.dumps(best,indent=2))
 def write(path,rr,fields):
  with path.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rr)
 write(ROOT/'results/tuning_16_candidates.csv',candidates,list(candidates[0]))
 results=[]
 for i,s in enumerate(SCENARIOS,1):
  for mode in ['Fixed flow','PI']:
   a=simulate(s,mode,best['Kp_kg_s_K'],best['Ti_s']);m=metrics(a,s,mode);results.append(m)
   with (ROOT/f'results/{i:02d}_{mode.replace(" ","_")}.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(HEADERS);w.writerows(a)
 write(ROOT/'results/performance_12_cases.csv',results,list(results[0]))
 y,u=initial();area=math.pi*(P['vessel_ID_mm']+2*P['vessel_wall_mm'])/1000*P['jacket_height_mm']/1000
 summary={'reaction':'Hypothetical A -> B, first order, exothermic','initial_states':dict(zip(HEADERS[1:5],y.tolist())),'nominal_coolant_kg_s':u,'residence_time_s':P['reactor_volume_m3']/P['feed_flow_m3_s'],'working_liquid_height_mm':P['reactor_volume_m3']/(math.pi*(P['vessel_ID_mm']/2000)**2)*1000,'cad_jacket_volume_m3':P['jacket_volume_m3'],'jacket_heat_transfer_area_m2':area,'assumed_UA_W_K':P['UA_W_K'],'implied_assumed_U_W_m2_K':P['UA_W_K']/area,'selected_tuning':best,'tuning_scenario_evaluations':48,'performance':results}
 (ROOT/'results/study_summary.json').write_text(json.dumps(summary,indent=2));(ROOT/'results/model_inputs.json').write_text(json.dumps(P,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run_study()

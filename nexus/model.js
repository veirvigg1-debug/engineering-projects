(function(root,factory){const api=factory(typeof module==='object'?require('./sentinel.js'):root.Sentinel,typeof module==='object'?require('./aqua.js'):root.Aqua);if(typeof module==='object')module.exports=api;else root.Nexus=api})(globalThis,(S,A)=>{
const H=168,scale=330/7,base={feed:500,tds:3000,water:1.6,dispose:1.1,power:.12,gas:.10,gridCO2:.4,gasCO2:.22,pv:90,gridLimit:180,minService:99};
const scenarios=[
 {name:'Normal week',q:1,c:1,aging:1,water:25,ambient:1,outage:0,power:1,pv:1,heat:1},
 {name:'Heat wave',q:1.05,c:1.1,aging:.85,water:20,ambient:1.4,outage:0,power:1.35,pv:1.1,heat:.7},
 {name:'Water restriction',q:.85,c:1.1,aging:1,water:8,ambient:1,outage:0,power:1,pv:1,heat:1},
 {name:'Membrane aging',q:1,c:1.3,aging:.75,water:25,ambient:1,outage:0,power:1,pv:1,heat:1},
 {name:'Grid interruption',q:1,c:1,aging:1,water:25,ambient:1,outage:6,power:1.5,pv:.8,heat:1},
 {name:'Compound disruption',q:.85,c:1.25,aging:.8,water:8,ambient:1.25,outage:6,power:1.5,pv:.65,heat:.8}
];
const baseline={temp:320,ro:0,hx:0,tank:0,heat:0,battery:0};
function designs(){let a=[];for(let temp of [320,325,330])for(let ro of [0,.55,.65,.75])for(let hx of [0,.65,.85])for(let tank of (ro?[0,60,120]:[0]))for(let heat of (hx?[0,200]:[0]))for(let battery of [0,150,300])a.push({temp,ro,hx,tank,heat,battery});return a}
function run(d,i=base,s=scenarios[0],trace=false){
let reactor=S.steady(d.temp),u=S.utility(reactor.C,d.temp,100,reactor.Tc,S.P.UA,d.hx);
let ro=d.ro?A.evaluate({type:'single',r1:d.ro,r2:0,rp:1,flux:22},{...A.defaults,flow:i.feed,tds:i.tds,minRecovery:0},{name:s.name,q:s.q,c:s.c,a:s.aging,b:1+(1-s.aging)*1.6,e:1,d:1,w:1}):null;
let capex=(ro?ro.capex:0)+d.hx*24000+d.tank*450+d.heat*180+d.battery*350;
// Each representative week starts empty; no free electricity, heat, or reused water.
let tank=0,heat=0,battery=0,tot={demand:0,product:0,water:0,reused:0,discharge:0,grid:0,solar:0,heatRecovered:0,gas:0,variable:0,co2:0,unserved:0,roBypass:0,waterResidual:0,energyResidual:0,heatResidual:0,peakGrid:0,waterDemand:0,roProduct:0,roFeed:0,roReject:0,spill:0,batteryCharge:0,batteryDischarge:0},rows=[];
for(let h=0;h<H;h++){
 let hod=h%24,day=Math.floor(h/24),peak=hod>=7&&hod<19,price=i.power*s.power*(peak?1.3:.75);
 let pv=i.pv*s.pv*Math.max(0,Math.sin(Math.PI*(hod-6)/12)),outage=day===2&&hod>=16&&hod<16+s.outage,gridCap=outage?0:i.gridLimit;
 let target=(peak?3.0:2.0)*S.utility(S.steady(320).C,320,100,S.steady(320).Tc,S.P.UA,0).product*60;
 let required=target/(u.product*60),maxTrains=Math.min(4,required);
 let feed=i.feed*s.q/24,roMax=ro&&ro.feasible?ro.product.q/24:0,roEnergy=ro&&ro.feasible?ro.energy/24:0;
 let cap=pv+gridCap+Math.min(battery*.94,75),startTank=tank,startHeat=heat,startBatt=battery,op=null;
 // Choose largest feasible operating fraction, then use RO as far as available power and tank capacity allow.
 for(let k=10;k>=0;k--){
  let n=maxTrains*k/10,load=12+u.power*n*s.ambient,wd=5+2*n;
  if(load>cap+1e-9)continue;
  let fraction=roEnergy?Math.min(1,Math.max(0,(cap-load)/roEnergy),Math.max(0,(wd+d.tank-tank)/roMax)):0;
  let rp=roMax*fraction,draw=Math.min(wd,tank+rp),fresh=wd-draw;
  if(fresh>s.water+1e-9)continue;
  op={n,load,wd,fraction,rp,draw,fresh};break;
 }
 if(!op){let essential=Math.min(12,cap);op={n:0,load:essential,wd:0,fraction:0,rp:0,draw:0,fresh:0};tot.unserved+=12-essential}
 let n=op.n,production=n*u.product*60,load=op.load+roEnergy*op.fraction,tankEnd=tank+op.rp-op.draw;
 tank=Math.min(d.tank,tankEnd);let spill=tankEnd-tank;
 let solarUsed=Math.min(pv,load),deficit=load-solarUsed;
 let grid=Math.min(gridCap,deficit);deficit-=grid;let discharge=Math.min(deficit,battery*.94,75);battery-=discharge/.94;deficit-=discharge;
 let charge=Math.min(Math.max(0,pv-solarUsed),75,(d.battery-battery)/.94);battery+=charge*.94;
 let demandHeat=(peak?85:25)*s.heat,availableHeat=n*u.heat,servedHeat=Math.min(demandHeat,availableHeat+heat),gas=demandHeat-servedHeat;
 let newHeat=heat+availableHeat-servedHeat,heatSpill=Math.max(0,newHeat-d.heat);heat=Math.min(d.heat,newHeat);
 let reject=feed-op.rp,variable=op.fresh*i.water+reject*i.dispose+grid*price+gas*i.gas+(ro?ro.q/24*op.fraction*A.constants.preCost:0);
 let co2=grid*i.gridCO2+gas*i.gasCO2;
 let wr=feed+startTank-op.draw-reject-tank-spill,er=pv+grid+discharge-load-charge-(pv-solarUsed-charge),hr=startHeat+availableHeat-servedHeat-heatSpill-heat;
 tot.waterResidual=Math.max(tot.waterResidual,Math.abs(wr));tot.energyResidual=Math.max(tot.energyResidual,Math.abs(er),Math.abs(startBatt+charge*.94-discharge/.94-battery));tot.heatResidual=Math.max(tot.heatResidual,Math.abs(hr));
 for(const [key,val] of Object.entries({demand:target,product:production,water:op.fresh,reused:op.draw,discharge:reject,grid,solar:solarUsed+charge,heatRecovered:servedHeat,gas,variable,co2,roBypass:feed*(1-op.fraction),waterDemand:op.wd,roProduct:op.rp,roFeed:feed*op.fraction,roReject:feed*op.fraction-op.rp,spill,batteryCharge:charge,batteryDischarge:discharge}))tot[key]+=val;
 tot.peakGrid=Math.max(tot.peakGrid,grid);
 if(trace)rows.push({h,production,target,water:op.fresh,reused:op.draw,tank,heat,battery,grid,pv,charge,discharge,gas,heatRecovered:servedHeat,outage,ro:op.rp,feed,effluent:reject,waterDemand:op.wd,spill,solarUsed,curtailed:pv-solarUsed-charge,heatAvailable:availableHeat,heatSpill,heatDemand:demandHeat,roBypass:feed*(1-op.fraction),pressure:ro&&ro.feasible?ro.maxPressure:0,tds:ro&&ro.feasible?ro.product.c:0,load});
}
let service=100*tot.product/tot.demand,annualCost=tot.variable*scale+capex*.185+(ro?ro.area*12:0);
return {d,scenario:s.name,...tot,service,annualCost,capex,annualCO2:tot.co2*scale,annualFresh:tot.water*scale,annualReuse:tot.reused*scale,annualProduct:tot.product*scale,roQuality:ro?ro.product.c:null,roPressure:ro?ro.maxPressure:null,roFeasible:ro?ro.feasible:null,roFailure:ro?ro.failures:[],feasible:service>=i.minService-1e-8&&tot.unserved<1e-8,rows};
}
function score(d,i){let cases=scenarios.map(s=>run(d,i,s));return {d,cases,nominal:cases[0],pass:cases.filter(x=>x.feasible).length,mean:cases.reduce((a,b)=>a+b.annualCost,0)/cases.length,worstService:Math.min(...cases.map(x=>x.service))}}
function optimize(i){let all=designs().map(d=>score(d,i));let robust=all.filter(x=>x.pass===scenarios.length).sort((a,b)=>a.mean-b.mean),nominal=all.filter(x=>x.nominal.feasible).sort((a,b)=>a.nominal.annualCost-b.nominal.annualCost);return {total:all.length,robust:robust.length,best:robust[0]||null,nominal:nominal[0]||null,reference:score(baseline,i),all}}
return {base,scenarios,designs,run,score,optimize,baseline,H,scale};
});

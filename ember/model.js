(function(root){
'use strict';
const defaults={mass:3600,flow:.16,loss:15,hot:180,ambient:25,charge:6,hold:2,discharge:6,threshold:90,target:55};
const cp=.9,airCp=1.005,segments=12;
function simulate(p,dt=10,record=true){
 const n=segments,C=p.mass*cp/n,cap=p.flow*airCp,ua=p.mass*.00032/n,eff=1-Math.exp(-ua/cap),temps=Array(n).fill(p.ambient);
 const duration=(p.charge+p.hold+p.discharge)*3600;
 let inE=0,outE=0,use=0,loss=0,low=0,qualified=0,history=[],maxResidual=0;
 function store(t,mode,outlet,power){if(record) history.push({hour:t/3600,mode,outlet,power,temps:[...temps],stored:temps.reduce((s,T)=>s+C*(T-p.ambient)/3600,0),qualified:use});}
 store(0,'Charge',p.ambient,0);
 for(let t=0;t<duration-1e-5;){
  const mode=t<p.charge*3600-1e-6?'Charge':t<(p.charge+p.hold)*3600-1e-6?'Hold':'Discharge';
  const boundary=mode==='Charge'?p.charge*3600:mode==='Hold'?(p.charge+p.hold)*3600:duration;
  const h=Math.min(dt,boundary-t), inlet=mode==='Charge'?p.hot:p.ambient;
  let tf=inlet, q=Array(n).fill(0);
  if(mode!=='Hold'){for(let j=0;j<n;j++){const k=mode==='Charge'?j:n-1-j,after=tf+(temps[k]-tf)*eff;q[k]=cap*(tf-after);tf=after;}}
  let air=mode==='Hold'?0:cap*(inlet-tf), leak=0;
  for(let k=0;k<n;k++){const l=p.loss/1000/n*(temps[k]-p.ambient);leak+=l;temps[k]+=h*(q[k]-l)/C}
  if(mode==='Charge')inE+=air*h/3600;
  if(mode==='Discharge'){const delivered=-air*h/3600;outE+=delivered;if(tf>=p.threshold){use+=delivered;qualified+=h/3600}else low+=delivered;}
  loss+=leak*h/3600;t+=h;
  let stored=temps.reduce((s,T)=>s+C*(T-p.ambient)/3600,0);maxResidual=Math.max(maxResidual,Math.abs(inE-outE-loss-stored));
  if(record&&(Math.abs(t/300-Math.round(t/300))<1e-7||t===boundary))store(t,mode,mode==='Hold'?null:tf,mode==='Discharge'?-air:0);
 }
 let stored=temps.reduce((s,T)=>s+C*(T-p.ambient)/3600,0);
 return {inE,outE,use,low,loss,stored,qualified,maxResidual,efficiency:inE?100*use/inE:0,history,cost:900+p.mass*.65+1400*p.flow+4500/(p.loss+5)};
}
function sweep(p){let rows=[];for(const mass of [1800,2400,3000,3600,4800,6000])for(const flow of [.10,.14,.18,.22,.26])for(const loss of [8,15,25]){let d={...p,mass,flow,loss};let cases=[d,{...d,hot:d.hot-15},{...d,ambient:d.ambient-10},{...d,hold:d.hold+2}];let vals=cases.map(c=>simulate(c,10,false));let worst=Math.min(...vals.map(v=>v.use));rows.push({mass,flow,loss,cost:vals[0].cost,nominal:vals[0].use,worst,pass:worst>=p.target});}rows.sort((a,b)=>a.cost-b.cost);return {rows,best:rows.find(x=>x.pass)||null}}
const api={defaults,simulate,sweep};if(typeof module!=='undefined')module.exports=api;root.Ember=api;
})(typeof globalThis!=='undefined'?globalThis:this);

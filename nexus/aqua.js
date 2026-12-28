(function(root,factory){const api=factory();if(typeof module==='object')module.exports=api;else root.Aqua=api})(globalThis,()=>{
const defaults={flow:500,tds:3000,water:1.6,dispose:1.1,power:.12,days:330,minRecovery:55,maxTDS:150,maxBrine:12000,maxPressure:25};
const constants={A:2.8552,B:.23,osm:.85,pumpEta:.76,loss:1,preEnergy:.12,preCost:.10,memCost:180,stageCost:25000,crf:.15,maint:.035,replacement:12};
const scenarios=[
 {name:'Nominal',q:1,c:1,a:1,b:1,e:1,d:1,w:1},
 {name:'Salinity surge',q:1,c:1.3,a:1,b:1,e:1,d:1,w:1},
 {name:'Production surge',q:1.1,c:1,a:1,b:1,e:1,d:1,w:1},
 {name:'Membrane aging',q:1,c:1,a:.75,b:1.4,e:1,d:1,w:1},
 {name:'Utility shock',q:1,c:1,a:1,b:1,e:1.5,d:1.3,w:.9},
 {name:'Combined stress',q:1.1,c:1.15,a:.8,b:1.2,e:1.25,d:1.15,w:1}
];
const types={single:'Single-pass RO',recovery:'Concentrate recovery',polish:'Permeate polishing',hybrid:'Recovery + polishing'};
function stage(q,c,r,area,s){const K=constants,qp=q*r,qb=q-qp,J=qp*1000/(24*area),B=K.B*s.b,beta=B/(J+B);
const cp=beta*c*(2-r)/(2*(1-r)+beta*r),cb=(q*c-qp*cp)/qb,mean=(c+cb)/2;
const pressure=J/(K.A*s.a)+K.osm*(mean-cp)/1000+K.loss;
const kwh=q*pressure/36/K.pumpEta;
return {q,c,r,area,J,qp,qb,cp,cb,pressure,kwh, saltIn:q*c/1000,saltOut:(qp*cp+qb*cb)/1000}}
function mix(a,b){let q=a.q+b.q;return {q,c:q>0?(a.q*a.c+b.q*b.c)/q:0}}
function layout(d,nomQ){let q1=nomQ*d.r1, qB=nomQ-q1;
const areas=[q1*1000/(24*d.flux)];
if(d.type==='recovery'||d.type==='hybrid'){let q2=qB*d.r2;areas.push(q2*1000/(24*d.flux));q1+=q2}
if(d.type==='polish'||d.type==='hybrid'){areas.push(q1*d.rp*1000/(24*d.flux))}
return areas}
function evaluate(d,i,s=scenarios[0]){let q=i.flow*s.q,c=i.tds*s.c;let areas=layout(d,i.flow),stageList=[],a=stage(q,c,d.r1,areas[0],s);stageList.push(a);
let product={q:a.qp,c:a.cp},brines=[{q:a.qb,c:a.cb}];
if(d.type==='recovery'||d.type==='hybrid'){let b=stage(a.qb,a.cb,d.r2,areas[stageList.length],s);stageList.push(b);product=mix(product,{q:b.qp,c:b.cp});brines=[{q:b.qb,c:b.cb}]}
if(d.type==='polish'||d.type==='hybrid'){let b=stage(product.q,product.c,d.rp,areas[stageList.length],s);stageList.push(b);product={q:b.qp,c:b.cp};brines.push({q:b.qb,c:b.cb})}
const reject=brines.reduce(mix,{q:0,c:0});let K=constants;
let area=areas.reduce((a,b)=>a+b,0),capex=K.memCost*area+K.stageCost*areas.length;
let capAnnual=capex*K.crf,maint=capex*K.maint+K.replacement*area;
let energy=q*K.preEnergy+stageList.reduce((a,b)=>a+b.kwh,0);
let annualEnergy=energy*i.power*s.e*i.days,pretreatment=q*K.preCost*i.days,disposal=reject.q*i.dispose*s.d*i.days;
let grossAvoided=product.q*(i.water*s.w+i.dispose*s.d)*i.days;
let net=grossAvoided-annualEnergy-pretreatment-capAnnual-maint;
let recovery=100*product.q/q,maxPressure=Math.max(...stageList.map(x=>x.pressure)),maxBrine=Math.max(...stageList.map(x=>x.cb));
let constraints={water:recovery>=i.minRecovery-1e-8,quality:product.c<=i.maxTDS,pressure:maxPressure<=i.maxPressure,brine:maxBrine<=i.maxBrine,flux:stageList.every(x=>x.J<=28)};
let failures=Object.entries(constraints).filter(x=>!x[1]).map(x=>x[0]);
return {d,s:s.name,q,c,product,reject,stageList,area,capex,capAnnual,maint,energy,annualEnergy,pretreatment,disposal,grossAvoided,net,recovery,maxPressure,maxBrine,sec:energy/product.q,feasible:failures.length===0,failures,waterError:q-product.q-reject.q,saltError:(q*c-product.q*product.c-reject.q*reject.c)/1000}
}
function designs(){let out=[];for(let type of Object.keys(types))for(let r1 of [.4,.45,.5,.55,.6,.65,.7,.75,.8])for(let flux of [14,18,22,25])for(let r2 of (type==='recovery'||type==='hybrid'?[.15,.25,.35,.45,.55]:[0]))for(let rp of (type==='polish'||type==='hybrid'?[.8,.9,.95]:[1]))out.push({type,r1,r2,rp,flux});return out}
function score(d,i){let cases=scenarios.map(s=>evaluate(d,i,s));let nominal=cases[0],worst=cases.reduce((a,b)=>a.net<b.net?a:b),mean=cases.reduce((a,b)=>a+b.net,0)/cases.length;return {d,nominal,cases,worst,mean,robust:cases.every(x=>x.feasible),pass:cases.filter(x=>x.feasible).length}}
function optimize(i){let all=designs().map(d=>score(d,i)),nom=all.filter(x=>x.nominal.feasible).sort((a,b)=>b.nominal.net-a.nominal.net),rob=all.filter(x=>x.robust).sort((a,b)=>b.mean-a.mean);let best=rob[0]||null,nominal=nom[0]||null;
const frontier=[];for(let x of rob.slice().sort((a,b)=>b.nominal.recovery-a.nominal.recovery||b.mean-a.mean)){if(frontier.length===0||x.mean>frontier.at(-1).mean+1e-7)frontier.push(x)}
return {total:all.length,nominalCount:nom.length,robustCount:rob.length,best,nominal,frontier,all}}
return {defaults,constants,scenarios,types,stage,layout,evaluate,designs,score,optimize}
});

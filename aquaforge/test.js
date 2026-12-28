const A=require('./model.js'),assert=require('node:assert/strict'),fs=require('fs');
const d=A.defaults,o=A.optimize(d);
let maxWater=0,maxSalt=0,maxStageSalt=0;for(const x of o.all)for(const v of x.cases){maxWater=Math.max(maxWater,Math.abs(v.waterError));maxSalt=Math.max(maxSalt,Math.abs(v.saltError));assert(v.product.c>=0&&v.reject.c>=0&&v.energy>0);for(const s of v.stageList){maxStageSalt=Math.max(maxStageSalt,Math.abs(s.saltIn-s.saltOut));assert(s.cp<=s.c&&s.cb>=s.c)}}
assert(maxWater<1e-9&&maxSalt<1e-8&&maxStageSalt<1e-8);assert(o.best.robust&&o.nominal.nominal.feasible&&o.nominal.pass<6);assert(o.best.mean===Math.max(...o.all.filter(x=>x.robust).map(x=>x.mean)));
const reference=A.score({type:'single',r1:.6,r2:0,rp:1,flux:22},d);
const strict=A.optimize({...d,maxTDS:25});assert(strict.best&&strict.best.d.type!=='single');
const summary={total:o.total,cases:o.total*A.scenarios.length,nominalCount:o.nominalCount,robustCount:o.robustCount,maxWater,maxSalt,maxStageSalt,best:o.best,nominal:o.nominal,reference,strictBest:strict.best,frontier:o.frontier};
fs.writeFileSync('results.json',JSON.stringify(summary,null,2));let sample=o.all.flatMap(x=>x.cases.map(v=>({type:x.d.type,r1:x.d.r1,r2:x.d.r2,rp:x.d.rp,flux:x.d.flux,scenario:v.s,q:v.q,c:v.c,product:v.product.q,cp:v.product.c,reject:v.reject.q,cb:v.reject.c,pressure:v.maxPressure,maxBrine:v.maxBrine,energy:v.energy,net:v.net,feasible:v.feasible,failures:v.failures.join('|')})));
const fields=Object.keys(sample[0]);fs.writeFileSync('design_sweep.csv',[fields.join(','),...sample.map(x=>fields.map(k=>x[k]).join(','))].join('\n'));
console.log(JSON.stringify({total:o.total,cases:summary.cases,robust:o.robustCount,maxWater,maxSalt,strictBest:strict.best.d,best:o.best.d,mean:o.best.mean,casePass:o.best.pass},null,2));

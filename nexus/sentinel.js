/* Project Sentinel — educational CSTR digital twin. Time in min; L, mol, J, K. */
(function(root,factory){const api=factory();if(typeof module==='object')module.exports=api;else root.Sentinel=api})(globalThis,()=>{
const P={V:100,q:100,rho:1000,cp:0.239,H:50000,EA:8750,k0:7.2e10,UA:50000,cf:1,tf:350,dt:0.02,COP:3,pressure:80000,pumpEta:.65,price:.12,trip:343};
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
const k=T=>P.k0*Math.exp(-P.EA/T);
function steady(T,q=P.q,tf=P.tf,ua=P.UA){const C=(q/P.V)*P.cf/(q/P.V+k(T));const Tc=T-(q/P.V*(tf-T)+P.H/(P.rho*P.cp)*k(T)*C)/(ua/(P.V*P.rho*P.cp));return {T,C,Tc}}
function rhs(C,T,q,tf,tc,ua){let rate=k(T)*C;return [q/P.V*(P.cf-C)-rate,q/P.V*(tf-T)+P.H/(P.rho*P.cp)*rate+ua/(P.V*P.rho*P.cp)*(tc-T)]}
function rk(C,T,q,tf,tc,ua,h=P.dt){let a=rhs(C,T,q,tf,tc,ua),b=rhs(C+h*a[0]/2,T+h*a[1]/2,q,tf,tc,ua),c=rhs(C+h*b[0]/2,T+h*b[1]/2,q,tf,tc,ua),d=rhs(C+h*c[0],T+h*c[1],q,tf,tc,ua);return [C+h*(a[0]+2*b[0]+2*c[0]+d[0])/6,T+h*(a[1]+2*b[1]+2*c[1]+d[1])/6]}
function utility(C,T,q,tc,ua,eps){const cooling=Math.max(0,ua*(T-tc)/60000),pump=q/60000*P.pressure/P.pumpEta/1000,heat=Math.max(0,eps*q*P.rho*P.cp*(T-295)/60000),power=cooling/P.COP+pump,product=q*(P.cf-C);return {cooling,pump,heat,power,product,cost:power*P.price,conversion:(1-C/P.cf)*100,intensity:product>0?power/(60*product):null}}
const labels={none:'Nominal operation',fouling:'Jacket fouling',feed:'Hot feed',pump:'Feed pump degradation',sensor:'Temperature sensor bias',coolant:'Coolant delivery mismatch',trip:'Severe cooling loss'};
function init(){let s=steady(320);return {t:0,C:s.C,T:s.T,Tc:s.Tc,cmd:s.Tc,tcExpected:s.Tc,integral:0,sp:320,flow:100,feed:350,eps:.65,mode:'auto',manual:s.Tc,fault:'none',tripped:false,uaEst:P.UA,diag:'Nominal',q:100,tf:350,ua:P.UA,sensor:s.T,refT:s.T,...utility(s.C,s.T,100,s.Tc,P.UA,.65)}}
function step(s,h=P.dt){let oldT=s.T,oldC=s.C;let q=s.flow*(s.fault==='pump'?.65:1),tf=s.feed+(s.fault==='feed'?8:0),ua=P.UA*(s.fault==='fouling'?.65:s.fault==='trip'?.08:1),bias=s.fault==='sensor'?5:0;
let e=s.sp-(s.T+bias),base=steady(s.sp,s.flow,s.feed).Tc,raw=base+2.2*e+s.integral;let cmd=s.mode==='auto'?clamp(raw,265,315):s.manual;
if(s.mode==='auto'&&((raw>=265&&raw<=315)||(raw<265&&e>0)||(raw>315&&e<0)))s.integral+=.95*e*h;
if(s.T>=P.trip)s.tripped=true;
if(s.tripped){q=0;cmd=265;}
s.tcExpected+=(cmd-s.tcExpected)*(1-Math.exp(-h/.18));let target=cmd+(s.fault==='coolant'?8:0),tc=s.Tc+(target-s.Tc)*(1-Math.exp(-h/.18));let remain=h;while(remain>1e-10){let hh=Math.min(remain,.2/(1+k(s.T)),.5/(1+Math.abs(rhs(s.C,s.T,q,tf,tc,ua)[1])));let states=rk(s.C,s.T,q,tf,tc,ua,hh);s.C=states[0];s.T=states[1];remain-=hh;}s.Tc=tc;s.t+=h;s.cmd=cmd;s.q=q;s.tf=tf;s.ua=ua;s.sensor=s.T+bias;s.refT=s.T;
let dT=(s.T-oldT)/h,midT=(s.T+oldT)/2,midC=(s.C+oldC)/2;
let estimate=(dT-q/P.V*(tf-midT)-P.H/(P.rho*P.cp)*k(midT)*midC)*P.V*P.rho*P.cp/(tc-midT);
if(Math.abs(tc-midT)>2&&Number.isFinite(estimate))s.uaEst+=(estimate-s.uaEst)*(1-Math.exp(-h/.35));
s.diag=s.tripped?'High-high trip • feed isolated':Math.abs(s.sensor-s.refT)>2?'Temperature sensor disagreement':(!s.tripped&&q<s.flow*.85)?'Feed flow below command':tf>s.feed+4?'Feed inlet temperature high':s.uaEst<P.UA*.82?'Heat transfer degraded':Math.abs(tc-s.tcExpected)>5?'Coolant tracking deviation':'Nominal';
Object.assign(s,utility(s.C,s.T,q,tc,ua,s.eps));return s}
function optimize(minConv=8,flow=100,feed=350){let all=[];for(let T=305;T<=330.0001;T+=.25){let z=steady(T,flow,feed);let u=utility(z.C,T,flow,z.Tc,P.UA,.65);if(z.Tc>=265&&z.Tc<=315&&u.conversion>=minConv&&u.intensity!==null)all.push({...z,...u})}return all.sort((a,b)=>a.intensity-b.intensity)}
return {P,k,steady,rhs,rk,utility,init,step,optimize,labels,clamp}
});

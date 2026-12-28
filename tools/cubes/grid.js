// India as a grid of squares, read out of the site itself: outline, seat, district, people, night light, highways, rail, rivers, dams
const {chromium}=require('playwright'),fs=require('fs');const peek=require(process.env.B+'/fix/peek.js');
(async()=>{const part=+process.argv[2],parts=+process.argv[3],b=await chromium.launch(),p=await b.newPage();await peek(p);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8125/new/#villages');await p.waitForFunction(()=>window.__x&&window.__x.ev('ready'),null,{timeout:60000});
const r=await p.evaluate(async([part,parts])=>{const ev=__x.ev;return ev(`(async()=>{
 const s=7.5,X0=0,Y0=0,NX=Math.ceil(1000/s),NY=Math.ceil(1100/s),q=document.createElement('canvas').getContext('2d');
 const at=(x,y)=>Math.floor(y/s)*NX+Math.floor(x/s),P={},L1={},L0={},A={};
 const ids=L.lo.F.map(f=>f.p.i).sort().filter((_,i)=>i%${parts}==${part});let bad=[];const Q=[];await cenB();
 for(const id of ids){try{await openDistrict(id)}catch(e){bad.push(id);continue}
  if(L.vi.id!=id){bad.push(id);continue}
  const R=[];L.vi.F.forEach((f,ix)=>{if(!f.g_&&!f.path)return;let c,b;try{c=f.c;b=f.b}catch{return}if(!c||c[0]>1e8)return;const r=place(ix),k=at(c[0],c[1]);const g=L.vi.grp[L.vi.lead[ix]??ix];R.push([k,Math.max(0,r.own)/(g?g.length:1)]);const w=Math.max(.01,(b[1][0]-b[0][0])*(b[1][1]-b[0][1]));A[k]=(A[k]||0)+w;L1[k]=(L1[k]||0)+w*r.l23;L0[k]=(L0[k]||0)+w*r.l12});const T=R.reduce((a,x)=>a+x[1],0),t=CEN.get(id).p;Q.push([id,Math.round(T),t]);for(const[k,v]of R)P[k]=(P[k]||0)+v*t/T}
 return{s,NX,NY,P,L0,L1,A,bad,Q,n:ids.length}})()`)},[part,parts]);
fs.writeFileSync(process.env.B+`/cube/v${part}.json`,JSON.stringify(r));console.log(part,r.n,'bad',r.bad.length,Object.values(r.P).reduce((a,b)=>a+b,0));await b.close()})();

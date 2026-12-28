// the squares themselves: which lie in India, and their seat, district, highways, rails, rivers and dams
const {chromium}=require('playwright'),fs=require('fs');const peek=require(process.env.B+'/fix/peek.js');
(async()=>{const b=await chromium.launch(),p=await b.newPage();await peek(p);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8125/new/#dev');await p.waitForFunction(()=>window.__x&&window.__x.ev('ready&&!!DV&&!!RV'),null,{timeout:60000}).catch(e=>console.log('wait',e.message.slice(0,90)));
const r=await p.evaluate(async()=>__x.ev(`(async()=>{const s=7.5,NX=Math.ceil(1000/s),NY=Math.ceil(1100/s),c=document.createElement('canvas').getContext('2d'),C=[];
 const fl=await(await fetch('data/devl.json')).json(),rv=await(await fetch('data/rivers.json')).json();
 const hitF=(F,x,y)=>{for(const f of F){const b=f.b;if(x<b[0][0]||x>b[1][0]||y<b[0][1]||y>b[1][1])continue;if(c.isPointInPath(f.path,x,y))return f.p.i}return null};
 for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){let n=0;const D=[];for(let a=0;a<5;a++)for(let b=0;b<5;b++){const x=(i+(a+.5)/5)*s,y=(j+(b+.5)/5)*s;if(c.isPointInPath(IND,x,y)){n++;D.push([Math.hypot(a-2,b-2),x,y])}}if(!n)continue;D.sort((a,b)=>a[0]-b[0]);const g=F=>{const m={};for(const[,x,y]of D){const h=hitF(F,x,y);if(h)m[h]=(m[h]||0)+1}return Object.entries(m).sort((a,b)=>b[1]-a[1])[0]?.[0]||null};C.push([i,j,n,g(L.ac.F),g(L.ls.F),g(L.lo.F),hitF(ST.map(s=>({b:s.b,path:s.path,p:{i:s.c}})),D[0][1],D[0][2])])}
 return{s,NX,NY,C}})()`));
fs.writeFileSync(process.env.B+'/cube/base.json',JSON.stringify(r));console.log(r.C.length,'squares',r.C.filter(c=>c[3]).length,'with a seat',r.C.filter(c=>c[2]>=9).length);await b.close()})();

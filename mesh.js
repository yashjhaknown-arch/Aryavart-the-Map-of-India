/* The shapes of the raised map: borders are thinned, places become blocks, blocks become triangles.
   A helper outside the page does this work, so the page never stands still. The page uses the same code itself where a browser has no helpers. */
(()=>{'use strict';
/* thin and round every shared border once, so neighbours still fit together */
const round=(P,q)=>{const n=P.length;if(n<3)return P;const o=[P[0]];for(let i=1;i<n-1;i++){const[x,y]=P[i],[a,b]=P[i-1],[c,d]=P[i+1];if(Math.hypot(a+c-2*x,b+d-2*y)<q*8)o.push(P[i]);else o.push([x*.75+a*.25,y*.75+b*.25],[x*.75+c*.25,y*.75+d*.25])}o.push(P[n-1]);return o};
/* p: one border as x,y,x,y... on the sheet */
function thin1(p,tol){const n=p.length>>1,P=Array(n);for(let i=0;i<n;i++)P[i]=[p[2*i],p[2*i+1]];if(n<3)return P;
 const keep=new Uint8Array(n),st=[[0,n-1]];keep[0]=keep[n-1]=1;if(P[0][0]==P[n-1][0]&&P[0][1]==P[n-1][1]){let b=0,m=0;for(let i=1;i<n-1;i++){const e=(P[i][0]-P[0][0])**2+(P[i][1]-P[0][1])**2;if(e>b){b=e;m=i}}if(!m)return P;keep[m]=1;st[0]=[0,m];st.push([m,n-1])}
 while(st.length){const[i,j]=st.pop(),[ax,ay]=P[i],dx=P[j][0]-ax,dy=P[j][1]-ay,l=dx*dx+dy*dy;let b=tol*tol,m=0;for(let q=i+1;q<j;q++){let ex=P[q][0]-ax,ey=P[q][1]-ay;const u=l?Math.max(0,Math.min(1,(ex*dx+ey*dy)/l)):0;ex-=u*dx;ey-=u*dy;const e=ex*ex+ey*ey;if(e>b){b=e;m=q}}if(m){keep[m]=1;st.push([i,m],[m,j])}}
 return round(P.filter((_,i)=>keep[i]),tol*1.1)}
/* A: borders; the result is a topology whose borders are already on the sheet */
function*thinG(A,tol){const arcs=[];for(let i=0;i<A.length;i++){arcs.push(thin1(A[i],tol));if(!(i&31))yield}return{type:'Topology',arcs,objects:{}}}
const full=g=>{for(;;){const n=g.next();if(n.done)return n.value}},thin=(...a)=>full(thinG(...a));
/* the polygons of a place, put together from its thinned borders */
const polys=(G,T)=>G.map(p=>p.map(r=>{let o=[];for(const i of r){if(o.length)o.pop();const a=T[i<0?~i:i];if(i<0)for(let k=a.length-1;k>=0;k--)o.push(a[k]);else for(const q of a)o.push(q)}while(o.length<4)o.push(o[0]);return o}));
const area=r=>{let s=0;for(let i=0,j=r.length-1;i<r.length;j=i++)s+=(r[j][0]-r[i][0])*(r[j][1]+r[i][1]);return s/2};
/* polys: one entry per area, each a list of polygons in map units; grp: which state an area is in */
function*bld(polys,grp){const vt=[],ix=[],ln=[],two=[new Map,new Map];let nv=0;const V=(x,y,nx,ny,nz,z,i)=>{vt.push(x,y,nx,ny,nz,z,i);return nv++},key=(a,b)=>{const p=a[0]*4096+a[1],q=b[0]*4096+b[1];return p<q?p+'_'+q:q+'_'+p};/* groups from 100 up are a second set of areas on the same ground */
  for(let i=0;i<polys.length;i++){const M=polys[i],own=two[grp[i]>=100?1:0];if(!(i&15))yield;for(const G of M)for(const r of G)for(let j=1;j<r.length;j++){const k=key(r[j-1],r[j]),o=own.get(k);own.set(k,o===undefined?grp[i]:o===grp[i]?-2:-1)}}
  for(let i=0;i<polys.length;i++){const M=polys[i],own=two[grp[i]>=100?1:0];if(!(i&7))yield;for(const G of M){const g=G.filter((r,j)=>r.length>3);if(!g.length||g[0]!==G[0])continue;const flat=[],holes=[];g.forEach((r,j)=>{if(j)holes.push(flat.length/2);for(let q=0;q<r.length-1;q++)flat.push(r[q][0],r[q][1])});const T=(earcut.default||earcut)(flat,holes),b=nv;for(let q=0;q<flat.length;q+=2)V(flat[q],flat[q+1],0,0,1,1,i);for(let q=0;q<T.length;q+=3){const[a,c,d]=[T[q]*2,T[q+1]*2,T[q+2]*2],w=(flat[c]-flat[a])*(flat[d+1]-flat[a+1])-(flat[d]-flat[a])*(flat[c+1]-flat[a+1]);w<0?ix.push(b+T[q],b+T[q+1],b+T[q+2]):ix.push(b+T[q],b+T[q+2],b+T[q+1])}
    g.forEach((r,j)=>{const f=(area(r)>0)==(j==0)?1:-1,m=r.length-1,Z=[];for(let q=1;q<=m;q++){const dx=(r[q][0]-r[q-1][0])*f,dy=(r[q][1]-r[q-1][1])*f,l=Math.hypot(dx,dy);Z[q]=l?[dy/l,dx/l]:Z[q-1]||[1,0]}
     const mid=(q,w)=>{const a=Z[q],b=Z[w],d=a[0]*b[0]+a[1]*b[1];if(d<.35)return a;const x=a[0]+b[0],y=a[1]+b[1],l=Math.hypot(x,y)||1;return[x/l,y/l]};
     for(let q=1;q<=m;q++){const P0=mid(q,q>1?q-1:m),P1=mid(q,q<m?q+1:1),A=f>0?r[q-1]:r[q],B=f>0?r[q]:r[q-1],nA=f>0?P0:P1,nB=f>0?P1:P0;if(A[0]==B[0]&&A[1]==B[1])continue;const a=V(A[0],A[1],nA[0],nA[1],0,0,i),c=V(B[0],B[1],nB[0],nB[1],0,0,i),d=V(B[0],B[1],nB[0],nB[1],0,1,i),e=V(A[0],A[1],nA[0],nA[1],0,1,i);ix.push(a,d,c,a,e,d);const o=own.get(key(r[q-1],r[q]))==-2?0:1;ln.push([A,B,o,i])}})}}yield;
  const buf=(n,fill)=>{const b=new ArrayBuffer(n*16),f=new Float32Array(b),s=new Int8Array(b),u=new Uint32Array(b);fill(f,s,u);return b},v=buf(nv,(f,s,u)=>{for(let i=0;i<nv;i++){const p=i*7;f[i*4]=vt[p];f[i*4+1]=vt[p+1];for(let j=0;j<4;j++)s[i*16+8+j]=Math.round(vt[p+2+j]*127);u[i*4+3]=vt[p+6]}}),l=buf(ln.length*2,(f,s,u)=>ln.forEach(([A,B,o,i],q)=>[A,B].forEach((p,j)=>{const v=q*2+j;f[v*4]=p[0];f[v*4+1]=p[1];s[v*16+8]=o*127;s[v*16+11]=127;u[v*4+3]=i})));
  return{n:polys.length,v,x:new Uint32Array(ix),l}}
self.Mesh={thinG,thin,full,bld};
/* the helper. It keeps finished models on this device, packed (k: the name of one), and hands them out again */
if(typeof document=='undefined'){const box=()=>caches.open('aryavart'),
 pack=m=>new Blob([new Uint32Array([m.n,m.v.byteLength,m.x.byteLength,m.l.byteLength]),m.v,m.x,m.l]),
 open=b=>{const[n,v,x,l]=new Uint32Array(b,0,4);if(b.byteLength!=16+v+x+l)throw'short';return{n,v:b.slice(16,16+v),x:new Uint32Array(b.slice(16+v,16+v+x)),l:b.slice(16+v+x)}},
 get=async k=>{try{const h=await(await box()).match(k);return h?open(await new Response(h.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()):0}catch{return 0}},
 keep=async(k,b)=>{try{const c=await box();await c.delete(k.split('?')[0],{ignoreSearch:true});await c.put(k,new Response(b.stream().pipeThrough(new CompressionStream('gzip'))))}catch{}},
 /* borders in one long row (p, each starting at o), places as lists of borders */
 make=({p,o,G,grp,tol})=>{if(!self.earcut)importScripts('lib/earcut.min.js');const T=[];for(let i=0;i+1<o.length;i++)T.push(o[i+1]>o[i]?thin1(p.subarray(o[i],o[i+1]),tol):[]);return full(bld(G.map(g=>polys(g,T)),grp))};
 onmessage=async({data:q})=>{try{const m=q.p?make(q):await get(q.k),b=q.p&&q.k&&pack(m);postMessage({id:q.id,m},m?[m.v,m.x.buffer,m.l]:[]);if(b)setTimeout(keep,2500,q.k,b)}catch(e){postMessage({id:q.id,e:String(e)})}}}
})();

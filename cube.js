/* The homepage. India stands on small cubes. For every subject they whirl together into a thing (a wind turbine, a tap, a bulb)
   and settle again as the map of that subject. All movement is worked out on the graphics chip; this file only says where from and where to. */
(()=>{const $=i=>document.getElementById(i),root=$('front');if(!root||!window.files)return;
const calm=()=>matchMedia('(prefers-reduced-motion:reduce)').matches,nf=v=>Math.round(v).toLocaleString('en-IN'),HTML=document.documentElement,cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),
 hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)),dark=()=>{const m=HTML.dataset.mode||HTML.dataset.theme;return night||m=='dark'||m!='light'&&matchMedia('(prefers-color-scheme:dark)').matches},
 lakh=v=>v>=1e7?+(v/1e7).toFixed(1)+' crore':v>=1e5?+(v/1e5).toFixed(1)+' lakh':nf(v);
const cv=$('fc'),stage=$('fst'),lab=$('flb'),tipE=$('ftp');let night=false,Q=null,N=0,gl=null,hold2=null;

/* ---- the things, built of cubes (made by tools/cubes/things.js): where each cube stands, its colour, and whether it moves ---- */
const mixc=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),H=hex,rnd=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s)},done={};let TH={};
function build(k){if(done[k])return done[k];const t=TH[k],n=t.n,z=t.z,P=new Float32Array(3*N),K=new Uint8Array(4*N),R=new Float32Array(4*N);for(let i=0;i<N;i++){const s=Q.sh[i],v=s%n,c=t.c[t.K[v]],r=t.p[t.R[v]];P[3*i]=t.X[v]*t.q*z;P[3*i+1]=t.Y[v]*t.q*z;P[3*i+2]=t.Z[v]*t.q*z;K[4*i]=c[0];K[4*i+1]=c[1];K[4*i+2]=c[2];K[4*i+3]=r[2]==6?255:0;R.set([r[0]*z,r[1]*z,r[2],r[3]],4*i)}
 return done[k]={...t,P,K,R,q:t.q*z,fall:t.fall&&t.fall.map(v=>v*z)}}

/* ---- the scenes ---- */
const ramp=(a,t)=>{t=cl(t)*(a.length-1);const i=Math.min(a.length-2,t|0);return mixc(a[i],a[i+1],t-i)},RP=(...a)=>a.map(H),pick=(l,d)=>dark()?d:l,
 far=(L,n,min)=>{const o=[];for(const x of L){if(o.every(y=>Math.hypot(Q.mx[x.i]-Q.mx[y.i],Q.my[x.i]-Q.my[y.i])>min))o.push(x);if(o.length==n)break}return o},
 byD=(a,f)=>{const m=new Map;for(let i=0;i<N;i++){const d=Q.d[i];if(d==65535||!a[i])continue;const o=m.get(d)||{v:0,i,b:0};o.v+=a[i];if(a[i]>o.b){o.b=a[i];o.i=i}m.set(d,o)}return far([...m].map(([d,o])=>({...o,d})).sort((x,y)=>y.v-x.v).slice(0,40),4,.3).map(o=>({i:o.i,t:town(o.d),s:f(o.v)}))},
 town=d=>({'Medchal Malkajgiri':'Hyderabad','Bengaluru Urban':'Bengaluru','New Delhi':'Delhi','South 24 Parganas':'Kolkata'})[Q.ds[d][0]]||Q.ds[d][0],
 dn=i=>Q.d[i]==65535?'':`${Q.ds[Q.d[i]][0]}, ${ST[Q.ds[Q.d[i]][1]]||''}`,
 ST={an:'Andaman and Nicobar',ap:'Andhra Pradesh',ar:'Arunachal Pradesh',as:'Assam',br:'Bihar',ch:'Chandigarh',cg:'Chhattisgarh',dl:'Delhi',dn:'Dadra and Nagar Haveli and Daman and Diu',ga:'Goa',gj:'Gujarat',hr:'Haryana',hp:'Himachal Pradesh',jk:'Jammu and Kashmir',jh:'Jharkhand',ka:'Karnataka',kl:'Keralam',la:'Ladakh',ld:'Lakshadweep',mp:'Madhya Pradesh',mh:'Maharashtra',mn:'Manipur',ml:'Meghalaya',mz:'Mizoram',nl:'Nagaland',od:'Odisha',py:'Puducherry',pb:'Punjab',rj:'Rajasthan',sk:'Sikkim',tn:'Tamil Nadu',ts:'Telangana',tr:'Tripura',up:'Uttar Pradesh',uk:'Uttarakhand',wb:'West Bengal'},
 PC={BJP:'#e88b34',INC:'#3f8ccb',SP:'#b83d3c',AITC:'#35a067',DMK:'#8a3f58',TDP:'#ecc52f','JD(U)':'#2f9068',SHSUBT:'#e6a184',NCPSP:'#7fa9c9',SHS:'#dd5a30',RJD:'#74ab45',YSRCP:'#4fa3cf',CPM:'#cc3238',AAAP:'#2f66ab',IUML:'#4e9d52',JMM:'#669a2f',LJPRV:'#6f8fc0'};
const SC={
 people:{lab:'Taller: more people live there (census of 2011)',set(i){const v=cl((Q.p[i]/1.6e6)**.5);return[ramp(pick(RP('#d3d9f7','#8f93ea','#7a4fd0','#d8437f','#ffb02e'),RP('#2c3350','#5a5fc0','#8d5fe0','#e8568d','#ffc04a')),v*1.15),v]},tip:i=>`About ${lakh(+Q.p[i].toPrecision(2))} people`,tops:()=>far([...Q.p.keys()].filter(i=>Q.d[i]!=65535).sort((a,b)=>Q.p[b]-Q.p[a]).slice(0,60).map(i=>({i,t:town(Q.d[i]),s:''})),5,.3)},
 votes:{get lab(){const c=new Map;for(const l of Q.ls)c.set(l[2],(c.get(l[2])||0)+1);const L=[...c].sort((a,b)=>b[1]-a[1]);return L.slice(0,6).map(([p,n])=>`<span><i style="background:${PC[Q.pt[p]]}"></i>${({AITC:'Trinamool',INC:'Congress'})[Q.pt[p]]||Q.pt[p]} ${n}</span>`).join('')+`<span><i style="background:#93a09f"></i>Others ${L.slice(6).reduce((a,x)=>a+x[1],0)}</span><span>Taller: a bigger winning margin</span>`},set(i){const l=Q.l[i]==65535?null:Q.ls[Q.l[i]];return l?[mixc(H(PC[Q.pt[l[2]]]||'#93a09f'),[255,255,255],dark()?0:.1),cl(l[3]/62)**1.15]:[pick(H('#dfe3e2'),H('#2b3437')),0]},tip:i=>{const l=Q.l[i]==65535?null:Q.ls[Q.l[i]];return l?`<b>${l[0]}</b>${Q.pt[l[2]]} won by ${l[3]} points`:''},own:1,tops:()=>[]},
 water:{lab:'Darker blue and taller: more village homes have a tap',live:.05,set(i){const v=Q.d[i]==65535?-1:Q.ds[Q.d[i]][2];return v<0?[pick(H('#e3e3dc'),H('#2b3437')),0]:[ramp(pick(RP('#f1d9a7','#e9dfbb','#a9dbe4','#4aa9de','#1c62b8'),RP('#8a6a3a','#6f7a62','#3f97ab','#45ade6','#7fd0ff')),(v-20)/80),cl((v-20)/80)**2*.42]},tip:i=>Q.d[i]==65535||Q.ds[Q.d[i]][2]<0?'No figure for this district':`${Q.ds[Q.d[i]][2]}% of village homes have a tap`,tops:()=>[]},
 dams:{lab:'Blue: rivers. Orange: the largest lakes behind dams',set(i){const d=Q.dm[i];if(d)return[ramp(RP('#f6b26a','#ee7d2e','#c94a1c'),d[1]/9000),.12+.88*cl((d[1]/12300)**.55)];const r=Q.rv[i];return r?[pick(H(['','#a8d6ee','#6cbbe6','#2f86cf'][r]),H(['','#2d5a78','#3b86b8','#5db8f0'][r])),r==3?.035:.015]:[pick(H('#ecebdf'),H('#273034')),0]},tip:i=>Q.dm[i]?`<b>${Q.dm[i][2]}</b>Its lake holds ${nf(Q.dm[i][1])} million cubic metres`:Q.rv[i]?'A river runs through here':'',tops:()=>far(Q.dam.map(d=>({i:d[0],t:d[2],s:nf(d[1])+' million m³'})),4,.3)},
 roads:{lab:'Yellow: National Highways. Red: expressways',set(i){const x=Q.xp[i],h=Q.nh[i];return x>4?[H('#dd4b2a'),.22+.5*cl(x/90)]:h>4?[ramp(pick(RP('#f3d28a','#efa632','#d9801c'),RP('#8a6a2c','#d99a35','#ffc45c')),h/110),.03+.2*cl(h/150)]:[pick(H('#e6eae0'),H('#262f31')),0]},tip:i=>Q.nh[i]>4||Q.xp[i]>4?[Q.xp[i]>4?`${nf(Q.xp[i])} km of expressway`:'',Q.nh[i]>4?`${nf(Q.nh[i])} km of National Highway`:''].filter(Boolean).join('<br>'):'No highway here',tops:()=>[]},
 rail:{lab:'Violet: railway lines. Pink: metro',set(i){const m=Q.mt[i],r=Q.rl[i];return m>1?[H('#e23d78'),.2+.8*cl((m/190)**.6)]:r>3?[ramp(pick(RP('#cdc4ea','#8d7ad6','#4c39a4'),RP('#4a4377','#8c7be0','#c3b6ff')),r/85),.02+.16*cl(r/160)]:[pick(H('#ecebee'),H('#262d31')),0]},tip:i=>Q.mt[i]>1||Q.rl[i]>3?[Q.mt[i]>1?`${nf(Q.mt[i])} km of metro line`:'',Q.rl[i]>3?`${nf(Q.rl[i])} km of railway`:''].filter(Boolean).join('<br>'):'No railway here',tops:()=>byD(Q.mt,()=>'')},
 wind:{lab:'Taller: more wind turbines',live:.34,set(i){const w=Q.w[i];return w?[ramp(RP('#7cc8f0','#2f7fe0','#2450c8','#2fc79a'),Math.log(1+w)/7.2),.05+.95*cl((w/1100)**.55)]:[pick(H('#d5e4ec'),H('#24323a')),0]},tip:i=>Q.w[i]?`${nf(Q.w[i])} wind turbine${Q.w[i]>1?'s':''}`:'No wind turbine on the open map',tops:()=>far(Q.wd.map(([d,n])=>{let b=-1;for(let i=0;i<N;i++)if(Q.d[i]==d&&(b<0||Q.w[i]>Q.w[b]))b=i;return{i:b,t:Q.ds[d][0],s:nf(n)+' turbines'}}),4,.2)},
 light:{lab:'Brighter and taller: more light at night, seen from space',night:1,live:.0,set(i){const v=cl((Q.g[i]/10/14)**.62);return[ramp(RP('#262a44','#3f3560','#7a3f73','#e06a3a','#ffc547','#fff6d2'),v),v*.62]},tip:i=>Q.g[i]?`${(Q.g[i]/10/Q.gm).toFixed(1)} times India’s average night light`:'',tops:()=>{const L=[...Array(N).keys()].sort((a,b)=>Q.g[b]-Q.g[a]).filter(i=>Q.d[i]!=65535&&Q.p[i]>4e5).slice(0,60);return far(L.map(i=>({i,t:town(Q.d[i]),s:''})),6,.24)}}};
const made={};
function scene(k){const id=k+(dark()?1:0);if(made[id])return made[id];const s=SC[k],C=new Uint8Array(4*N);for(let i=0;i<N;i++){const[c,h]=s.set(i);C[4*i]=c[0];C[4*i+1]=c[1];C[4*i+2]=c[2];C[4*i+3]=Math.round(255*cl(h))}return made[id]=C}

/* ---- drawing ---- */
const HM=.36,HB=.011,TG=3.55,END=5.3,ZM=1.13,CS=7.5/545*.92*ZM;
const HEAD=`#version 300 es
precision highp float;precision highp int;
layout(location=0) in vec3 c;layout(location=1) in vec3 n;layout(location=2) in vec2 m;layout(location=3) in vec4 r;layout(location=4) in vec4 ka;layout(location=5) in vec4 kb;layout(location=6) in vec3 o;layout(location=7) in vec4 ko;layout(location=8) in vec4 pr;
uniform float T,time,Tl;uniform vec4 V;uniform vec4 Mt;uniform vec4 Ot;uniform vec4 F;uniform vec4 G;uniform float qo;
const vec3 MO=vec3(0.,.07,0.);const float cs=${CS.toFixed(6)},HM=${HM},HB=${HB};
float e(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
float k1,k2,k3,k4,d,hA,hB;vec3 pm(vec3 p){p.xy=vec2(p.x*Mt.z-p.y*Mt.w,p.x*Mt.w+p.y*Mt.z);return vec3(p.x,p.y*Mt.x+p.z*Mt.y,-p.y*Mt.y+p.z*Mt.x);}
vec3 po(vec3 p){p=vec3(p.x*Ot.z+p.z*Ot.w,p.y,-p.x*Ot.w+p.z*Ot.z);return vec3(p.x,p.y*Ot.x-p.z*Ot.y,p.y*Ot.y+p.z*Ot.x);}
vec3 thing(){vec3 q=o;float s=time*pr.w;if(pr.z>.5&&pr.z<1.5){vec2 a=q.xy-pr.xy;q.xy=pr.xy+vec2(a.x*cos(s)-a.y*sin(s),a.x*sin(s)+a.y*cos(s));}else if(pr.z>1.5&&pr.z<2.5)q.y=F.x-fract((F.x-q.y)/F.y+time*(.8+.12*r.x))*F.y;else if(pr.z>3.5&&pr.z<4.5)q.x=fract((q.x+1.)/F.z-time*F.w/F.z)*F.z-1.;return q;}
void when(){d=clamp(length(m)/1.19,0.,1.);k1=e((T-.5*d)/.8);k2=e((T-1.05-.6*r.x)/.85);k3=e((T-${TG}-.25*r.y)/.65);k4=e((T-${TG}-.2-.7*d)/.75);hA=HB+ka.a*HM;hB=HB+kb.a*HM*(1.+G.x*(sin(m.x*8.+m.y*5.-time*2.4)-.2));}
vec3 place(vec3 q){vec3 a=pm(vec3(m,hA*.5))+MO,b=pm(vec3(m,hB*.5))+MO;float g=atan(m.y,m.x)+1.9*T*T*.55+T*.8,u=6.283*r.z,R=.56+.12*T+.13*sqrt(r.w)*cos(u);vec3 w=vec3(cos(g)*R,sin(g)*R*.96,.32+.17*sin(u));vec3 t=po(q)+vec3(0.,0.,.3);
 vec3 p=mix(mix(a,w,k1),t,k2);vec3 f=b+vec3(r.x-.5,r.y-.5,.35*r.z)*.42*(1.-k4);return mix(p,mix(p,f,k3),step(.0001,k3));}
mat3 rot(){vec3 a=normalize(r.xyz-.5+vec3(.001));float g=(k1-k2)*9.*(r.w-.35)+(k3-k4)*8.*(r.x-.4),s=sin(g),k=cos(g),z=1.-k;return mat3(a.x*a.x*z+k,a.x*a.y*z+a.z*s,a.x*a.z*z-a.y*s,a.x*a.y*z-a.z*s,a.y*a.y*z+k,a.y*a.z*z+a.x*s,a.x*a.z*z+a.y*s,a.y*a.z*z-a.x*s,a.z*a.z*z+k);}
vec4 out4(vec3 p){float w=(5.-p.z)/5.;return vec4(p.x*V.x+V.z*w,p.y*V.y+V.w*w,-p.z*.34*w,w);}
`,VS=HEAD+`out vec3 col;out vec2 uv;
void main(){when();uv=abs(n.x)>.5?c.yz:abs(n.y)>.5?c.xz:c.xy;vec3 q=thing(),p=place(q);float kk=k1*(1.-k4);mat3 A=mat3(pm(vec3(1.,0.,0.)),pm(vec3(0.,1.,0.)),pm(vec3(0.,0.,1.))),O=mat3(po(vec3(1.,0.,0.)),po(vec3(0.,1.,0.)),po(vec3(0.,0.,1.))),R=rot();
 mat3 B=mat3(mix(A[0],O[0],kk),mix(A[1],O[1],kk),mix(A[2],O[2],kk));vec3 s=mix(mix(vec3(cs,cs,hA),vec3(qo),k1),vec3(cs,cs,hB),k4);vec3 nn=normalize(B*(R*n));
 float l=.66+.36*max(dot(nn,normalize(vec3(-.5,.72,.66))),0.);float map=1.-kk;l*=mix(1.,mix(.8,1.,c.z+.5),map*step(HB*1.5,s.z));
 float on=G.y*(T<${TG}?0.:clamp((Tl-.9*r.x-(1.-kb.a)*.5)*2.2,0.,1.));vec3 kB=mix(kb.rgb,mix(vec3(.13,.14,.23),kb.rgb*(1.+.1*sin(time*1.7+r.x*50.)*kb.a),on),G.y);
 float ga=ko.a*k2*(1.-k3);col=mix(mix(ka.rgb,ko.rgb,k2),kB,k3)*mix(l,1.06,max(max(ga*.75,G.y*k4*smoothstep(.12,.5,kb.a)),G.z*(1.-k1)*smoothstep(.12,.5,ka.a)));
 if(pr.z>5.5&&G.w>.5)col*=mix(1.,.9+.14*sin(time*5.),ga);gl_Position=out4(p+B*(R*(c*s)));}`,
FS=`#version 300 es
precision mediump float;in vec3 col;in vec2 uv;out vec4 f;void main(){vec2 a=abs(uv)*2.;f=vec4(col*(1.-.13*smoothstep(.72,1.,max(a.x,a.y))),1.);}`,
VH=HEAD+`void main(){when();vec3 q=thing(),p=place(q);float kk=k1*(1.-k4);vec2 L=vec2(.95,-.62);float h=mix(hA,hB,step(${TG},T));vec3 a=pm(vec3(m+c.xy*cs+L*c.z*(h-HB),HB*1.06))+MO;vec3 up=vec3(0.,Ot.x,Ot.y),fw=vec3(0.,-Ot.y,Ot.x),L3=vec3(.5,0.,0.)-up-fw*.3,b=p+L3*(dot(up,p-vec3(0.,0.,.3))+.88)+(vec3(c.x,0.,0.)+fw*c.y)*qo;if(h<=HB*1.6)a=pm(vec3(m,HB))+MO;gl_Position=out4(mix(a,b,kk));}`,
FH=`#version 300 es
precision mediump float;uniform float al;out vec4 f;void main(){f=vec4(0.,0.,0.,al);}`,
VG=HEAD+`out vec4 g;void main(){when();vec3 p=place(o);float a=smoothstep(.16,.9,kb.a)*G.y*k4*clamp((Tl-.9*r.x-(1.-kb.a)*.5)*1.6,0.,1.)+smoothstep(.16,.9,ka.a)*G.z*(1.-k1);vec4 z=out4(p+vec3(0.,0.,.02));gl_Position=a>.01?z:vec4(2.,2.,2.,1.);gl_PointSize=min(90.,(8.+44.*kb.a)*F.y*2.*(1.+.08*sin(time*2.+r.x*40.)));g=vec4(1.,.66,.3,a*.36);}`,
FG=`#version 300 es
precision mediump float;in vec4 g;out vec4 f;void main(){float d=length(gl_PointCoord-.5)*2.,a=g.a*pow(max(0.,1.-d),2.2);f=vec4(g.rgb*a,a*.0);}`;
let PR={},B1={},va=null,W=0,Hh=0,dpr=1,U=1,cx=0,cy=0,lost=false;
function start3(){gl=cv.getContext('webgl2',{alpha:true,antialias:true,stencil:true,depth:true,premultipliedAlpha:true,powerPreference:'low-power'});if(!gl)return false;
 const mk=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS)&&!gl.isContextLost())throw gl.getShaderInfoLog(x);gl.attachShader(p,x)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS)&&!gl.isContextLost())throw gl.getProgramInfoLog(p);const u={};for(const n of['T','time','Tl','V','Mt','Ot','F','G','qo','al'])u[n]=gl.getUniformLocation(p,n);return{p,u}};
 PR={cube:mk(VS,FS),shade:mk(VH,FH),glow:mk(VG,FG)};
 const f=[],F=[[0,0,1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,-1]];for(const n of F){const a=n[0]?[0,1,0]:[1,0,0],b=[n[1]*a[2]-n[2]*a[1],n[2]*a[0]-n[0]*a[2],n[0]*a[1]-n[1]*a[0]];for(const[u,v]of[[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]])f.push(...[0,1,2].map(i=>(n[i]+u*a[i]+v*b[i])/2),...n)}
 const h=[];/* the shadow of a block: its foot, and its top moved along the light */const O=[[-.5,-.5,0],[-.5,.5,0],[.5,.5,0],[.5,.5,1],[.5,-.5,1],[-.5,-.5,1]];for(const t of[[0,1,2],[0,2,3],[0,3,4],[0,4,5]])for(const i of t)h.push(...O[i],0,0,1);
 const buf=d=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,gl.DYNAMIC_DRAW);return b};
 const ml=new Float32Array(2*N),rs=new Float32Array(4*N);for(let i=0;i<N;i++){ml[2*i]=Q.mx[i];ml[2*i+1]=Q.my[i];for(let j=0;j<4;j++)rs[4*i+j]=rnd(i%97,i/97|0,j*3.1)}
 B1={box:buf(new Float32Array(f)),hull:buf(new Float32Array(h)),m:buf(ml),r:buf(rs),a:buf(new Uint8Array(4*N)),b:buf(new Uint8Array(4*N)),o:buf(new Float32Array(3*N)),k:buf(new Uint8Array(4*N)),p:buf(new Float32Array(4*N))};va={cube:gl.createVertexArray(),shade:gl.createVertexArray(),glow:gl.createVertexArray()};wire();return true}
function wire(){const at=(b,l,n,t,z,st=0,of=0,dv=1)=>{gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,t,z,st,of);gl.vertexAttribDivisor(l,dv)};
 for(const k in va){gl.bindVertexArray(va[k]);const d=k=='glow'?0:1;if(d){const g=k=='cube'?B1.box:B1.hull;at(g,0,3,gl.FLOAT,false,24,0,0);at(g,1,3,gl.FLOAT,false,24,12,0)}at(B1.m,2,2,gl.FLOAT,false,0,0,d);at(B1.r,3,4,gl.FLOAT,false,0,0,d);at(B1.a,4,4,gl.UNSIGNED_BYTE,true,0,0,d);at(B1.b,5,4,gl.UNSIGNED_BYTE,true,0,0,d);at(B1.o,6,3,gl.FLOAT,false,0,0,d);at(B1.k,7,4,gl.UNSIGNED_BYTE,true,0,0,d);at(B1.p,8,4,gl.FLOAT,false,0,0,d)}gl.bindVertexArray(null)}
const put=(b,d)=>{gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferSubData(gl.ARRAY_BUFFER,0,d)};
/* where things stand: cur is the map that lies there, run a change under way, want the subject the reader has scrolled to */
let cur='',run=null,want='',landed=0,raf=0,last=0,px=0,py=0,ax=0,ay=0,busy=0,lean=0,slow=0,seen=0;
const dusk=k=>{night=!!SC[k].night;document.body.classList.toggle('fnt',night)};
function begin(to){dusk(to);const from=cur,b=build(to),B=scene(to);run={from,to,t:0,b,first:!from};
 if(gl){const t=B1.a;B1.a=B1.b;B1.b=t;if(!from){const z=B.slice();for(let i=3;i<z.length;i+=4)z[i]=0;put(B1.a,z)}put(B1.b,B);put(B1.o,b.P);put(B1.k,b.K);put(B1.p,b.R);wire()}cur=to;labels(0);keyL(to);kick()}
const keyL=k=>{const h=SC[k].lab;$('fky').innerHTML=h;cv.setAttribute('aria-label','Map of India. '+$('fky').textContent)};
function go(k){want=k;if(!Q)return;if(cur==k&&!run||run&&run.to==k)return;if(calm()||!gl||lost){dusk(k);cur=k;run=null;landed=1e3;if(gl&&!lost){const B=scene(k);put(B1.a,B);put(B1.b,B)}keyL(k);labels(1);kick();return}
 if(!run)begin(k)}
function kick(){busy=performance.now();if(!raf)raf=requestAnimationFrame(frame)}
function size(){const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;dpr=Math.min(devicePixelRatio||1,[2,1.5,1][lean]);W=w;Hh=h;cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);const side=w>900;U=side?Math.min(h*.445,w*.29):Math.min(h*.262,w*.44);cx=side?w*.665:w*.5;cy=side?h*.505:h*.285;if(cur&&!run)labels(1);kick()}
const tilt=.52;
function frame(now){raf=0;if(document.hidden||root.hidden||!seen){last=0;return}const dt=Math.min(.05,last?(now-last)/1e3:.016),gap=last?now-last:16;last=now;
 if(run&&stop!=null)run.t=stop;else if(run){run.t+=dt*(want!=run.to?2.4:1);if(gap>42&&run.t>.3&&gap<400){if(++slow>14&&lean<2){lean++;slow=0;size()}}else if(slow>0)slow-=.25;if(run.t>=END){run=null;landed=0;if(gl&&!lost){put(B1.a,scene(cur));}if(want!=cur){begin(want)}else labels(1)}}else landed+=dt;
 const ex=(px-ax)*.09,ey=(py-ay)*.09;ax+=ex;ay+=ey;draw(now/1e3);
 const s=SC[cur]||{},idle=now-busy>3e4;if(run||Math.abs(ex)+Math.abs(ey)>.0006||((s.live||s.night)&&!calm()&&!idle)){if(!run&&!(Math.abs(ex)+Math.abs(ey)>.0006))setTimeout(()=>{if(!raf)raf=requestAnimationFrame(frame)},30);else raf=requestAnimationFrame(frame)}else last=0}
function draw(t){if(!gl||lost)return flat();const s=SC[cur]||{},b=run?run.b:done[cur],T=run?(run.first?run.t+TG-1.5:run.t):END+1,st=run&&!run.first?run.from:'',sw=b?b.yaw+b.sway*Math.sin(t*.7):0,el=b?b.el:.2,ti=tilt+ay*.12,yw=ax*.1;
 if(run&&run.first&&T>END){run=null;landed=0;put(B1.a,scene(cur));labels(1);rested();if(want!=cur)begin(want)}
 gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clearStencil(0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT|gl.STENCIL_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
 const Tl=run?T-TG-.9:landed+2,set=p=>{gl.useProgram(p.p);const u=p.u;gl.uniform1f(u.T,T);gl.uniform1f(u.time,t%1e4);gl.uniform1f(u.Tl,Tl);gl.uniform4f(u.V,2*U/W,2*U/Hh,2*cx/W-1,1-2*cy/Hh);gl.uniform4f(u.Mt,Math.cos(ti),Math.sin(ti),Math.cos(yw),Math.sin(yw));gl.uniform4f(u.Ot,Math.cos(el),Math.sin(el),Math.cos(sw),Math.sin(sw));
  gl.uniform4f(u.F,b&&b.fall?b.fall[0]:0,b&&b.fall?b.fall[1]:p==PR.glow?dpr*U/300:1,b&&b.slide?b.slide[0]:2,b&&b.slide?b.slide[1]:0);gl.uniform4f(u.G,s.live||0,s.night?1:0,st&&SC[st].night?1:0,b&&b.glow?1:0);gl.uniform1f(u.qo,b?b.q*.985:.02)};
 gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);gl.disable(gl.BLEND);gl.bindVertexArray(va.cube);set(PR.cube);gl.drawArraysInstanced(gl.TRIANGLES,0,36,N);
 gl.disable(gl.CULL_FACE);if(lean<2){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.STENCIL_TEST);gl.stencilFunc(gl.EQUAL,0,255);gl.stencilOp(gl.KEEP,gl.KEEP,gl.INCR);gl.bindVertexArray(va.shade);set(PR.shade);gl.uniform1f(PR.shade.u.al,b&&b.glow&&run&&run.t<4?0:night?.3:dark()?.34:.15);gl.drawArraysInstanced(gl.TRIANGLES,0,12,N);gl.disable(gl.STENCIL_TEST)}
 if(s.night||st&&SC[st].night){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(va.glow);set(PR.glow);gl.drawArrays(gl.POINTS,0,N)}
 gl.depthMask(true);gl.disable(gl.BLEND);gl.bindVertexArray(null)}
/* without a graphics chip: the same map as a flat picture */
function flat(){const g=(hold2||(hold2=$('fc2'))).getContext('2d');hold2.hidden=false;cv.hidden=true;if(hold2.width!=Math.round(W*dpr)||hold2.height!=Math.round(Hh*dpr)){hold2.width=Math.round(W*dpr);hold2.height=Math.round(Hh*dpr)}g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,Hh);if(!cur)return;const C=scene(cur),z=7.5/545*ZM*U;for(let i=0;i<N;i++){g.fillStyle=`rgb(${C[4*i]},${C[4*i+1]},${C[4*i+2]})`;g.fillRect(cx+Q.mx[i]*U-z/2,cy-Q.my[i]*U*.9-z/2,z*.94,z*.86)}}
const flat0=()=>{if(!gl)flat()};
/* the same sum as in the shader: where a place of the map lies on the screen */
const onS=(x,y,h)=>{if(!gl||lost)return[cx+x*U,cy-y*U*.9,1];const ti=tilt+ay*.12,yw=ax*.1,a=x*Math.cos(yw)-y*Math.sin(yw),b=x*Math.sin(yw)+y*Math.cos(yw),v=b*Math.cos(ti)+h*Math.sin(ti),z=-b*Math.sin(ti)+h*Math.cos(ti),w=(5-z)/5;return[cx+a*U/w,cy-(v+.07)*U/w,z]};
function labels(on){lab.textContent='';if(!on||!cur)return;const s=SC[cur],C=scene(cur);s.top??=s.tops();lab.innerHTML=s.top.map((t,n)=>{const[x,y]=onS(Q.mx[t.i],Q.my[t.i],HB+C[4*t.i+3]/255*HM),r=x>W-118;return`<li class="${r?'r':x<70?'l':''}" style="left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;--i:${n}"><b>${t.t}</b>${t.s?`<span>${t.s}</span>`:''}</li>`}).join('')}
let stop=null;let hv=-1;function hover(x,y){if(!Q||run||!cur)return off();const C=scene(cur),R=Math.max(9,.013*U*1.5);let b=-1,bd=1e9;for(let i=0;i<N;i++){const[u,v]=onS(Q.mx[i],Q.my[i],HB+C[4*i+3]/255*HM),d=Math.hypot(u-x,v-y)-C[4*i+3]*.02;if(d<bd&&Math.hypot(u-x,v-y)<R){bd=d;b=i}}if(b<0)return off();if(b!=hv){hv=b;const s=SC[cur],t=s.tip(b),n=dn(b);if(!t&&!n)return off();tipE.innerHTML=(n?`<small>${n}</small>`:'')+t+(s.own||/^(<b>|No |A river)/.test(t)||!t?'':'<small>on this block, about 23 km wide</small>');tipE.hidden=false}const w=tipE.offsetWidth;tipE.style.transform=`translate(${cl(x+14,6,W-w-8)}px,${Math.max(6,y-tipE.offsetHeight-12)}px)`}
const off=()=>{hv=-1;tipE.hidden=true};

/* ---- the page ---- */
/* the search box stands in the opening text while that is on the screen, otherwise at the head of the page */
const fnd=document.querySelector('.find'),slot=$('fse'),side=()=>innerWidth>900;let inS=true;const seat=()=>{const w=!root.hidden&&(inS||!side());if(w==(fnd.parentNode==slot))return;if(!root.hidden&&fnd.contains(document.activeElement))return;w?slot.append(fnd):document.querySelector('.nav').before(fnd)};
new IntersectionObserver(E=>{inS=E[E.length-1].isIntersecting;seat()},{rootMargin:'-60px 0px 0px'}).observe(slot);new MutationObserver(()=>{seat();if(root.hidden){document.body.classList.remove('fnt');off()}}).observe(root,{attributes:true,attributeFilter:['hidden']});addEventListener('resize',seat);
document.addEventListener('click',e=>{const a=e.target.closest('a[href="#home"]');if(a&&!root.hidden&&!a.dataset.k){e.preventDefault();scrollTo({top:0,behavior:calm()?'auto':'smooth'})}});
const secs=[...root.querySelectorAll('.fs')],dots=$('fdt');
function watch(){const m=innerHeight*(innerWidth>900?.5:.62);let k='',b=1e9;for(const s of secs){const r=s.getBoundingClientRect(),d=r.top<=m&&r.bottom>=m?0:Math.min(Math.abs(r.top-m),Math.abs(r.bottom-m));if(d<b){b=d;k=s}}seen=k&&stage.getBoundingClientRect().bottom>40;if(!k)return;for(const s of secs)s.classList.toggle('on',s==k);for(const a of dots.children)a.setAttribute('aria-current',a.dataset.k==k.dataset.k);if(k.dataset.k!=want)go(k.dataset.k);else if(seen&&!raf)kick()}
let wq=0,yt=0;addEventListener('scroll',()=>{if(root.hidden)return;off();clearTimeout(yt);yt=setTimeout(()=>{if(!root.hidden&&/^(#home)?$/.test(location.hash))try{history.replaceState({y:scrollY},'')}catch{}},160);if(!wq)wq=requestAnimationFrame(()=>{wq=0;watch()})},{passive:true});
dots.onclick=e=>{const a=e.target.closest('a');if(!a)return;e.preventDefault();secs.find(s=>s.dataset.k==a.dataset.k).scrollIntoView({behavior:calm()?'auto':'smooth',block:innerWidth>900?'center':'start'})};
root.addEventListener('pointermove',e=>{const r=stage.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;if(e.pointerType=='mouse'&&!calm()){px=cl((x-cx)/W,-1,1);py=cl((y-cy)/Hh,-1,1);if(!raf&&cur&&!run&&Math.abs(px-ax)+Math.abs(py-ay)>.02)kick()}if(e.target.closest('.fb'))return off();hover(x,y);if(!run&&lab.firstChild)place()});
let lp=0;const place=()=>{if(lp)return;lp=setTimeout(()=>{lp=0;const C=cur&&scene(cur),T=SC[cur]&&SC[cur].top||[];[...lab.children].forEach((e,n)=>{const t=T[n];if(!t)return;const[x,y]=onS(Q.mx[t.i],Q.my[t.i],HB+C[4*t.i+3]/255*HM);e.style.left=x.toFixed(1)+'px';e.style.top=y.toFixed(1)+'px'})},60)};
root.addEventListener('click',e=>{if(e.target.closest('a,button,input,.fb'))return;const r=stage.getBoundingClientRect();hover(e.clientX-r.left,e.clientY-r.top)});root.addEventListener('pointerleave',off);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!root.hidden)kick()});new ResizeObserver(()=>{if(!root.hidden)size()}).observe(stage);
const again=()=>{if(Q&&cur&&!run){if(gl&&!lost){put(B1.a,scene(cur));put(B1.b,scene(cur))}kick()}};new MutationObserver(again).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme','data-mode']});matchMedia('(prefers-color-scheme:dark)').addEventListener('change',again);
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;run=null;kick()});cv.addEventListener('webglcontextrestored',()=>{lost=false;try{start3();cv.hidden=false;if(hold2)hold2.hidden=true;const k=cur;cur='';if(k){cur=k;put(B1.a,scene(k));put(B1.b,scene(k))}}catch{lost=true}kick()});
let asked=0,rested=()=>{};const load=()=>{asked=1;fetchQ().catch(e=>{console.error(e);asked=0;rested();$('fld').textContent='The picture did not load. The maps below still work.'})};
async function fetchQ(){const un=async f=>new Uint8Array(await new Response(new Blob([await files.get(f)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),[u,w]=await Promise.all([un('data/cube.bin'),un('data/things.bin')]);
 {const n=new DataView(w.buffer).getUint32(0,true);TH=JSON.parse(new TextDecoder().decode(w.subarray(4,4+n)));let o=4+n;for(const k in TH)for(const f of'XYZKR'){const l=TH[k].n;TH[k][f]=new(f<'X'?Uint8Array:Int8Array)(w.buffer,o,l);o+=l}}
 const n=new DataView(u.buffer).getUint32(0,true),J=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n)));N=J.n;let o=4+n;const p=new Uint32Array(u.buffer,o,N);o+=4*N;const S=()=>{const a=new Uint16Array(u.buffer.slice(o,o+2*N));o+=2*N;return a},k=S();
 Q={...J,p,k,d:S(),l:S(),g:S(),w:S(),nh:S(),xp:S(),rl:S(),mt:S(),rv:S(),mx:new Float32Array(N),my:new Float32Array(N),dm:[],sh:new Int32Array(N)};for(let i=0;i<N;i++){Q.mx[i]=((k[i]%J.x+.5)*J.s-505)/545*ZM;Q.my[i]=(545-(Math.floor(k[i]/J.x)+.5)*J.s)/545*ZM;Q.sh[i]=i}for(let i=N-1;i>0;i--){const j=Math.floor(rnd(i,7,3)*(i+1)),t=Q.sh[i];Q.sh[i]=Q.sh[j];Q.sh[j]=t}for(const d of J.dam)if(!Q.dm[d[0]])Q.dm[d[0]]=d;let s=0;for(let i=0;i<N;i++)s+=Q.g[i];Q.gm=s/N/10;
 if(window.WebGL2RenderingContext)try{if(!start3())gl=null}catch(e){console.warn(e);gl=null}
 size();$('fld').hidden=true;watch();if(want&&!cur)go(want);
 const L=secs.map(s=>s.dataset.k),nx=()=>{const k=L.shift();if(!k)return;if(gl&&!calm())build(k);setTimeout(()=>(window.requestIdleCallback||(f=>f()))(nx),120)};Front.rest.then(()=>setTimeout(nx,300));if(!gl||calm()){flat0();rested()}}
window.Front={rest:new Promise(r=>rested=r),show(){if(!Q&&!asked)load();if(run){run=null;landed=0;if(gl&&!lost)put(B1.a,scene(cur))}size();watch();if(cur)dusk(cur);kick()},peek:()=>({cur,want,run:run&&run.t,N,gl:!!gl,lean}),/* one moment of a change, held still */still(k,s){if(!run||run.to!=k){run=null;begin(k)}stop=s;run.t=s;kick()}};
setTimeout(()=>rested(),7e3);if(!root.hidden)load()})();

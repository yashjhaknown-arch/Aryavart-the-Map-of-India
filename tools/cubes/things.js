// The things on the first page, built of cubes.   node things.js CUBES   → data/things.bin   (CUBES: how many cubes the map has)
// Each thing is a rule that says which colour lies at a point of space. Only the skin is kept.
const fs=require('fs'),zlib=require('zlib'),path=require('path'),MAX=+process.argv[2]||6621;
const H=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)),cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mixc=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),rnd=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s)};
// a point's answer: [colour, how it moves (1 turns, 2 falls, 4 slides, 6 shines), centre x, centre y, speed]
const blade=(x,y,cx,cy,R,q)=>{const a=x-cx,b=y-cy,r=Math.hypot(a,b);if(r>R)return 0;if(r<R*.09)return 1;for(let i=0;i<3;i++){const t=i*2.0944+.35,u=a*Math.sin(t)+b*Math.cos(t),v=a*Math.cos(t)-b*Math.sin(t);if(u>0&&v>-Math.max(q*.72,.03*(1.25-u/R)*(R/.6))&&v<Math.max(q*.72,.075*(1.12-u/R)*(R/.6)))return u>R*.78?3:2}return 0};
const TH={
 wind:{q:.0285,yaw:.38,sway:.16,el:.3,f(x,y,z,q){const g=Math.hypot(x,z);if(y<-.70&&y>-.70-2.2*q&&g<.72)return[mixc(H('#4f9a3e'),H('#86bf55'),rnd(Math.round(x/q),1,Math.round(z/q))),0];
  for(const[cx,cz,h,R,w]of[[0,.06,.36,.6,1.5],[-.45,-.3,.02,.33,2.1],[.44,-.24,-.06,.3,-2.3]]){const zz=z-cz;if(Math.hypot(x-cx,zz)<(.05-.018*(y+.7))*(R/.6)**.5&&y>-.72&&y<h)return[H('#e9eef0'),0];if(Math.abs(x-cx)<.045*(R/.6)&&Math.abs(y-h)<.04*(R/.6)+q*.5&&zz>-.1*(R/.6)&&zz<.1*(R/.6)+q)return[H('#cdd6da'),0];
   if(Math.abs(zz-.1*(R/.6)-1.6*q)<q*.75){const b=blade(x,y,cx,h,R,q);if(b)return[b==3?H('#d9482f'):b==1?H('#b9c4ca'):H('#f4f7f8'),1,cx,h,w]}}return 0}},
 light:{q:.0335,yaw:.2,sway:.3,el:.16,glow:1,f(x,y,z,q){const g=Math.hypot(x,z),r=Math.hypot(x,y-.2,z);if(r<.47)return[mixc(H('#f0a51f'),H('#ffe27a'),cl((y+.2)/.75)),6];if(y>-.36&&y<=-.1&&g<.2+.62*Math.max(0,y+.36))return[H('#f0b32c'),6];
  if(y<=-.36&&y>-.68&&g<.185+(Math.round((y+.68)/(2*q))%2?.018:0))return[H(Math.round((y+.68)/(2*q))%2?'#aeb8bf':'#7f8b94'),0];if(y<=-.68&&y>-.75&&g<.1)return[H('#59636b'),0];
  if(Math.abs(z)<q*.8){const R=Math.hypot(x,y-.2),a=Math.atan2(y-.2,x)/Math.PI*6;if(R>.6&&R<.74&&Math.abs(a-Math.round(a))*R*.52<q*.9&&!(Math.round(a)==-3))return[H('#ffd45a'),6]}return 0}},
 water:{q:.0268,yaw:-.3,sway:.2,el:.3,fall:[.02,.5],f(x,y,z,q){const st='#b8c6ce',p=(a,b)=>Math.hypot(a,b);if(x>-.8&&x<-.72&&p(y-.34,z)<.2)return[H('#8b9aa3'),0];if(x>-.75&&x<.2&&p(y-.34,z)<.085)return[H(x>-.18&&x<-.02?'#a3b2ba':st),0];
  if(p(x+.1,z)<.05&&y>.34&&y<.62)return[H('#a3b2ba'),0];if(Math.abs(y-.64)<.035&&(Math.abs(z)<.045&&Math.abs(x+.1)<.24||Math.abs(x+.1)<.045&&Math.abs(z)<.24))return[H('#2874b2'),0];
  const a=x-.2,b=y-.2,R=p(a,b);if(a>=0&&b>=0&&p(R-.14,z)<.085)return[H(st),0];if(p(x-.34,z)<(y<.12?.1:.085)&&y>.06&&y<=.2)return[H(y<.12?'#8b9aa3':st),0];
  if(p(x-.34,z)<.05&&y>-.5&&y<=.05)return[mixc(H('#3f9fdb'),H('#a9dcf5'),rnd(Math.round(x/q),Math.round(y/q),Math.round(z/q))),2];
  const g=p(x-.34,z),Y=y+.58;if((g/.36)**2+(Y/.25)**2<1&&y<-.38&&!(g<.15&&y>-.45))return[mixc(H('#a94e29'),H('#d98150'),cl((y+.8)/.4)),0];if(g<.19&&g>.13&&y>=-.4&&y<-.31)return[H('#c4683a'),0];if(g<.15&&Math.abs(y+.46)<q)return[H('#3f9fdb'),0];
  if(y<-.8&&y>-.8-1.6*q&&p(x-.34,z)<.46)return[H('#d9c9a4'),0];return 0}},
 dams:{q:.0315,z:.88,yaw:.36,sway:.16,el:.4,fall:[.18,.76],f(x,y,z,q){const cz=-.16*(1-x*x*1.4),d=z-cz,wall=.09+.34*cl((.3-y)/.95),side=Math.abs(x);
  if(side>.6&&y>-.62&&y<.42-1.5*(1-side)*(side<1?1:0)+.1*Math.sin(z*7+x*3)&&side<1&&z>-.62&&z<.62)return[mixc(H('#5f8f45'),H('#9a8a5a'),cl(.5-y*.7)+.18*(rnd(Math.round(x/q),Math.round(y/q),Math.round(z/q))-.5)),0];
  if(d>0&&d<wall&&y>-.62&&y<.34&&side<=.86){const gate=side<.47&&Math.abs(x/.31-Math.round(x/.31))<.36;if(gate&&y>.12&&d>wall-1.6*q)return y>.26?[H('#5b6a73'),0]:[H('#7cc3ea'),0];if(gate&&y<=.2&&d>wall-1.5*q)return[mixc(H('#6bbbe8'),H('#e3f4fc'),rnd(Math.round(x/q),Math.round(y/q),3)**1.6),2];return[H(Math.round((y+.62)/(4*q))%2?'#cdd2d1':'#dfe3e1'),0]}
  if(d<=0&&side<=.9&&z>-.62&&y>.16&&y<.22)return[mixc(H('#2c7fc0'),H('#57a9dd'),rnd(Math.round(x/q),2,Math.round(z/q))),0];if(d<=0&&side<=.9&&z>-.62&&y<=.16&&y>-.62&&z<-.62+1.5*q)return[H('#2369a5'),0];
  if(d>=wall&&side<=.8&&z<.62&&y<-.56&&y>-.62)return[mixc(H('#3a92cf'),H('#bfe4f6'),rnd(Math.round(x/q),2,Math.round(z/q))**2),0];return 0}},
 roads:{q:.0262,z:.94,yaw:-.42,sway:.16,el:.34,slide:[2,.9],f(x,y,z,q){const az=Math.abs(z);for(const wx of[-.52,-.26,.52]){const r=Math.hypot(x-wx,y+.38);if(r<.135&&az>.17&&az<.29)return[H(r<.06?'#c9d2d6':Math.abs((x-wx)*(y+.38))<.0016&&r<.1?'#8b979d':'#23292c'),1,wx,-.38,-5]}
  if(x>-.8&&x<.72&&y>-.36&&y<-.28&&az<.2)return[H('#3a4347'),0];
  if(x>-.8&&x<.26&&y>-.28&&y<.36&&az<.29){const s=Math.round((x+.8)/.106)%2;if(y>.29)return[H('#f4c430'),0];if(y<-.2)return[H('#2f74b5'),0];if(az>.29-1.3*q){const u=Math.abs(((x+.8)/.212)%1-.5)*2,v=Math.abs((y-.04)/.13);if(u+v<.72)return[H('#fff3d6'),0]}return[H(s?'#d75b2a':'#c94f22'),0]}
  if(x>=.31&&x<.72&&y>-.28&&y<.3&&az<.27&&!(x>.6&&y>.04&&x-.6>(.3-y)*.42)){if(y>.04&&y<.22&&(x>.5||az>.27-1.3*q&&x>.4))return[H('#a9d8ee'),0];if(y<-.2)return[H('#f4c430'),0];return[H(y>.24?'#2f74b5':'#e2a01f'),0]}
  if(x>=.36&&x<.6&&y>=.3&&y<.42&&az<.23)return[H('#c94f22'),0];if(x>=.7&&x<.75&&y>-.34&&y<-.24&&az<.27)return[H('#aeb8bf'),0];if(x>=.72&&x<.75&&Math.abs(y+.14)<.035&&Math.abs(az-.19)<.035)return[H('#fff6cf'),6];
  if(y<-.515&&y>-.515-1.7*q&&Math.abs(x)<1&&az<.46){if(az>.37&&az<.41)return[H(((x+1)%.25)<.14?'#ffffff':'#59646a'),4];return[H('#59646a'),0]}return 0}},
 rail:{q:.0258,z:.9,yaw:-.5,sway:.14,el:.3,slide:[2,1.3],f(x,y,z,q){const n=cl((x-.34)/.6),top=.28-.44*n**2.1,w=.225*(1-.5*n**2.4),az=Math.abs(z);
  if(x>-1&&x<.94&&y>-.26&&y<top&&az<w-(y>.2?(y-.2)*.9:0)){if(y>-.02&&y<.13&&n<.52){const s=((x+1)%.155);return[H(s<.105&&az>w-1.4*q?'#26343c':'#1f5fa8'),0]}if(n>.3&&y>top-.13-.16*n&&y>-.06)return[H('#26343c'),0];if(y<-.17)return[H('#8d99a0'),0];if(y<-.1)return[H('#1f5fa8'),0];return[H('#f3f6f8'),0]}
  if(x>.8&&x<.95&&Math.abs(y+.14)<.03&&az<.1&&az>.05)return[H('#fff6cf'),6];
  if(y<=-.26&&y>-.37&&az>.09&&az<.19&&((x+1)%.32)<.17&&x<.82)return[H('#4a555b'),0];
  if(y<=-.38&&y>-.38-1.5*q&&Math.abs(az-.15)<q*.8&&Math.abs(x)<1)return[H('#9aa6ad'),0];if(y<=-.42&&y>-.42-1.5*q&&az<.27&&Math.abs(x)<1)return((x+1)%.125)<.062?[H('#8a6b4e'),4]:0;if(y<=-.46&&y>-.46-1.5*q&&az<.38&&Math.abs(x)<1)return[mixc(H('#b9b2a4'),H('#d5cfc2'),rnd(Math.round(x/q),2,Math.round(z/q))),0];return 0}},
 votes:{q:.0262,z:.94,yaw:-.34,sway:.2,el:.12,f(x,y,z,q){const ax=Math.abs(x),ay=Math.abs(y);if(ax>.5||ay>.8||z>.11||z<-.13)return 0;if(ax>.5-.03&&ay>.8-.03)return 0;if(z<.11-1.25*q)return[H('#d8cfba'),0];
  if(y>.58)return[H(Math.hypot(x-.36,y-.68)<.034?'#3aa655':y<.6?'#a79c84':ax<.24&&Math.abs(y-.69)<.03?'#a79c84':'#ece4d2'),0];const r=(.56-y)/.168,i=Math.floor(r),f=r-i;if(i>7||y<-.78)return[H('#ece4d2'),0];if(f<.14)return[H('#b9ae96'),0];
  if(Math.hypot((x-.355)/1.5,(f-.57)*.168)<.036)return[H(i==2?'#163c86':'#2a62c4'),0];if(Math.hypot(x-.19,(f-.57)*.168)<.026)return i==2?[H('#ff3b24'),6]:[H('#8c4038'),0];if(x>-.4&&x<-.22&&Math.abs(f-.57)<.3){const s=[0,1,2,3,0,1,2,3][i],u=(x+.31)/.09,v=(f-.57)/.3;return[H((s==0?u*u+v*v<.9:s==1?Math.abs(u)+Math.abs(v)<1:s==2?Math.abs(u)<.35||Math.abs(v)<.35:v<.8-1.6*Math.abs(u)&&v>-.8)?'#4b565c':'#fbf8ef'),0]}
  if(x>-.17&&x<.08&&Math.abs(f-.62)<.12)return[H('#8f8a7c'),0];return[H('#fbf8ef'),0]}},
 people:{q:.0262,yaw:.1,sway:.35,el:.16,f(x,y,z,q){for(const[cx,cz,s,c1,c2]of[[-.44,0,1,'#d9692b','#33485c'],[.12,.02,.94,'#8f2f6b','#8f2f6b'],[.55,.1,.62,'#2f8f7d','#d8a02c']]){const X=(x-cx)/s,Y=(y+.8)/s,Z=(z-cz)/s,g=Math.hypot(X,Z),a=Math.abs(X);if(Y<0||Y>1.6)continue;const hd=Math.hypot(X,Y-1.36,Z);
   if(hd<.165)return[H(Y>1.42||Z<-.05?'#2a2220':'#a9713f'),0];if(Y>1.16&&Y<1.25&&g<.06)return[H('#9c6537'),0];if(Y>.62&&Y<=1.18&&a<.215-.06*cl((Y-1.05)/.13)&&Math.abs(Z)<.12)return[H(c1),0];if(Y>.58&&Y<=1.14&&a>=.215&&a<.3&&Math.abs(Z)<.07)return[H(Y<.68?'#a9713f':c1),0];
   if(c1==c2){if(Y>.03&&Y<=.62&&Math.hypot(X,Z*1.4)<.2+.1*(.62-Y))return[H(Y<.1?'#e0b04a':c2),0]}else if(Y>.05&&Y<=.62&&Math.abs(a-.105)<.082&&Math.abs(Z)<.095)return[H(c2),0];if(Y<=.05&&Math.abs(a-.105)<.085&&Z>-.1&&Z<.16)return[H('#4a3426'),0]}
   if(y<-.8&&y>-.8-1.6*q&&Math.hypot(x/.95,z/.45)<1)return[H('#d9c9a4'),0];return 0}}};
const head={},body=[];
for(const k in TH){const t=TH[k];let q=t.q,V;for(;;){V=[];const n=Math.ceil(1.05/q),m=Math.ceil(.72/q),G=new Map,at=(i,j,l)=>{const id=(i+90)*40000+(j+90)*200+l+90;let v=G.get(id);if(v===undefined)G.set(id,v=t.f(i*q,j*q,l*q,q)||0);return v};
  for(let i=-n;i<=n;i++)for(let j=-n;j<=n;j++)for(let l=-m;l<=m;l++){const v=at(i,j,l);if(v&&!(at(i+1,j,l)&&at(i-1,j,l)&&at(i,j+1,l)&&at(i,j-1,l)&&at(i,j,l+1)&&at(i,j,l-1)))V.push([i,j,l,v])}
  if(V.length<=MAX)break;q*=1.02}
 let g=1,C,ci;for(;;g++){C=new Map;ci=V.map(v=>{const c=v[3][0].map(x=>Math.min(255,Math.round(x/g)*g)),s=c.join();if(!C.has(s))C.set(s,[C.size,c]);return C.get(s)[0]});if(C.size<=256)break}
 const R=new Map,ri=V.map(v=>{const r=[v[3][2]||0,v[3][3]||0,v[3][1],v[3][4]||0],s=r.join();if(!R.has(s))R.set(s,[R.size,r]);return R.get(s)[0]});
 const{f,...rest}=t;head[k]={z:1,...rest,q:+q.toFixed(6),n:V.length,c:[...C.values()].map(x=>x[1]),p:[...R.values()].map(x=>x[1])};
 for(const i of[0,1,2])body.push(Buffer.from(Int8Array.from(V,v=>v[i]).buffer));body.push(Buffer.from(ci),Buffer.from(ri));console.log(k,V.length,'cubes,',C.size,'colours')}
let J=Buffer.from(JSON.stringify(head));J=Buffer.concat([J,Buffer.alloc((4-J.length%4)%4,32)]);const L=Buffer.alloc(4);L.writeUInt32LE(J.length);
const o=zlib.gzipSync(Buffer.concat([L,J,...body]),{level:9});fs.writeFileSync(path.join(__dirname,'../../data/things.bin'),o);console.log('data/things.bin',o.length,'bytes');

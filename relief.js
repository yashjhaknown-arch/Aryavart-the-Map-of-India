/* A small relief engine: areas become blocks, a block's height carries a figure. WebGL2, no library beyond earcut. */
(()=>{'use strict';
const VS=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;
layout(location=0)in vec2 a;layout(location=1)in vec4 n;layout(location=2)in uint i;
uniform mat4 M;uniform float t,zs,hv,dl,hop;uniform int hot,hots,sel,pin,line;uniform vec3 edge,rim,mari;uniform float lw;uniform vec4 lc;uniform sampler2D D,A,B,V,G;uniform vec3 gz;
out vec4 c,c2;out vec2 w;out float vv,uu,vw;flat out uint id;flat out int top;
void main(){ivec2 q=ivec2(int(i)%1024,int(i)/1024);vec4 d=texelFetch(D,q,0);
 float u=clamp(t*(1.+dl)-d.z*dl,0.,1.);u=u*u*(3.-2.*u);float h=mix(d.y,d.x,u);int s=int(d.w);vec4 kb=texelFetch(B,q,0),ka=texelFetch(A,q,0);float va=ka.a<.004?(u<.985?kb.a:0.):kb.a<.004?(u>.015?ka.a:0.):mix(kb.a,ka.a,u);if(hop>0.)h+=hop*4.*u*(1.-u)*step(.02,distance(ka,kb));
 bool on=int(i)==hot||(hots>=0&&s==hots);if(on)h+=hv*(hots>=0?.012:.03);if(int(i)==pin)h+=.05;
 id=i;w=a;uu=u;vw=n.w;top=0;vec4 z=texelFetch(V,q,0);vv=mix(z.y,z.x,u);if(line==2){vec2 p=a+n.xy*lw;gl_Position=M*vec4(p.x,-p.y,h*zs,1.);gl_Position.z-=.0012*gl_Position.w;c=c2=lc;return;}
 gl_Position=M*vec4(a.x,-a.y,n.w*h*zs,1.);
 vec4 k=vec4(kb.a<.004?ka.rgb:ka.a<.004?kb.rgb:mix(kb.rgb,ka.rgb,u),va);if(hop>0.)k.rgb=mix(k.rgb,vec3(1.),1.3*u*(1.-u)*step(.02,distance(ka,kb)));vec4 kg=gz.z>0.?texelFetch(G,q,0):k;if(max(k.a,kg.a)<.004){gl_Position=vec4(2.,2.,2.,1.);c=c2=vec4(0.);return;}vec3 col=k.rgb,cg=kg.rgb;
 if(int(i)==sel||int(i)==pin)col=cg=mari;if(on){col=mix(col,vec3(1.),.22*hv);cg=mix(cg,vec3(1.),.22*hv);}
 if(line==1){bool st=n.x>.5;c=vec4(on&&hots<0?rim:int(i)==sel?rim:mix(col*.62,edge,st?.95:.45),(st?.95:.6)*k.a);c2=vec4(on&&hots<0?rim:mix(cg*.62,edge,st?.95:.45),(st?.95:.6)*kg.a);if(on&&hots<0)c.a=c2.a=1.;if(kb.a<.004&&ka.a>.004&&u<1.&&u>.015){float g=1.-smoothstep(.55,1.,u);c.rgb=mix(c.rgb,mari,g);c.a=mix(c.a,1.,g*.8);}gl_Position.z-=.0004*gl_Position.w;}
 else if(n.z>.5){c=vec4(col,k.a);c2=vec4(cg,kg.a);top=1;}
 else{float l=dot(n.xy,normalize(vec2(-.75,.55)))*.5+.5;float s=mix(.56,.92,l)*mix(.8,1.,n.w);c=vec4(col*s,k.a);c2=vec4(cg*s,kg.a);}}`;
const FS=`#version 300 es
precision highp float;precision highp int;in vec4 c,c2;uniform vec3 gz;in vec2 w;in float vv,uu,vw;flat in uint id;flat in int top;uniform int pick,s0,s1,line;uniform vec4 flood,sc;uniform float T,cell;uniform vec2 hub;out vec4 o;
uniform float cl;float ch(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y);}float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(ch(i),ch(i+vec2(1.,0.)),f.x),mix(ch(i+vec2(0.,1.)),ch(i+1.),f.x),f.y);}
float cloud(vec2 w,float T){if(cl<.004)return 1.;vec2 p=w*.0058-vec2(T*.05,-T*.02);return 1.-cl*smoothstep(.46,.7,vn(p)*.6+vn(p*2.1+7.)*.28+vn(p*4.3+3.)*.12);}
float hs(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y);}
/* rings from drops that fall at random places */
float rings(vec2 p,float g){vec2 q=p/g,b=floor(q);float s=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 e=b+vec2(x,y);float r=hs(e+3.7),t=T*(.16+.1*r)+r*9.,k=floor(t),f=t-k;vec2 m=e+.5+.7*(vec2(hs(e+k*1.7),hs(e+k*2.3+5.))-.5);float d=length(q-m),z=d-f*.95;s+=sin(z*34.)*exp(-abs(z)*13.)*(1.-f)*(1.-f);}return s;}
vec3 surf(int s,vec3 k,vec2 p,float v){
 if(s==1){float g=cell*7.,a=p.x/g,b=p.y/g,m=sin(a*2.1+T*.8+sin(b*1.7+T*.5)*1.5)*sin(b*2.5-T*.6+sin(a*1.3)*1.6);return k+v*(.17*rings(p,g*1.15)+.05*m+.1*smoothstep(.8,1.,m));}
 if(s==2){float e=fract((p.x+p.y)/cell/1.6);return k*(1.-.035*step(.5,e));}
 if(s==3){vec2 g=fract(p/cell)-.5;vec2 m=(floor(p/cell)+.5)*cell;float d=length(m-hub),q=fract(d/cell/34.-T*.16),z=exp(-q*7.),R=mix(.13,.4,v)*(1.+.42*z*v);return mix(sc.rgb,mix(k,vec3(1.),.35*z*(1.-sc.a)),smoothstep(R+.09,R-.05,length(g)));}
 if(s==4){vec2 g=abs(fract(p/cell/2.6)-.5);float l=smoothstep(.47,.5,max(g.x,g.y));vec2 h=abs(fract(p/cell/13.)-.5);l=max(l*.45,smoothstep(.492,.5,max(h.x,h.y)));return mix(k,sc.rgb,l*sc.a);}
 return k;}
void main(){if(pick==1){if(c.a<.01)discard;o=vec4(float((id+1u)&255u),float(((id+1u)>>8)&255u),float((id+1u)>>16),255.)/255.;return;}if(flood.a>0.){{if(c.a<.5)discard;o=flood;}return;}vec4 q=gz.z>0.&&distance(gl_FragCoord.xy,gz.xy)<gz.z?c2:c;if(q.a<.004)discard;vec3 k=q.rgb;
 if(top==1&&line==0&&c.a>.5&&(s0>0||s1>0))k=s0==s1?surf(s1,k,w,vv):mix(surf(s0,k,w,vv),surf(s1,k,w,vv),uu);
 o=vec4(k*cloud(w,T)*q.a,q.a);}`;
/* routes with things travelling along them */
const LV=`#version 300 es
precision highp float;layout(location=0)in vec3 A;layout(location=1)in vec3 B;layout(location=2)in vec4 m;uniform mat4 M;uniform vec2 px,hub;uniform float W,zb,only;out float s,o,r;flat out float ph,dm;
void main(){int i=gl_VertexID;bool e=i==1||i==2||i==4;float d=(i==2||i==4||i==5)?1.:-1.;vec4 a=M*vec4(A.x,-A.y,A.z+zb,1.),b=M*vec4(B.x,-B.y,B.z+zb,1.),p=e?b:a;vec2 t=(b.xy/b.w-a.xy/a.w)*px;float l=length(t);t=l>1e-4?t/l:vec2(1.,0.);p.xy+=(vec2(-t.y,t.x)*d+t*(e?.35:-.35))*W*2./px*p.w;p.z-=.0016*p.w;gl_Position=p;s=e?m.y:m.x;o=d;ph=m.z;dm=only<0.||m.w<-.5||abs(only-m.w)<.5?1.:0.;r=length((e?B.xy:A.xy)-hub);}`;
const LF=`#version 300 es
precision highp float;in float s,o,r;flat in float ph,dm;uniform vec4 c0,c1,f,g;uniform float W,T,rv;out vec4 O;
/* f: kind, speed, gap, length. g: half width of the line, half width of the traveller, opacity, both ways */
void main(){if(r>rv||dm<.5)discard;float d=abs(o)*W,a=c0.a*smoothstep(g.x+.6,max(0.,g.x-.4),d),k=0.;vec3 c=c0.rgb;float F=smoothstep(70.,0.,rv-r);c=mix(c,c1.rgb,F);a=min(1.,a*(1.+F));
 for(int j=0;j<2;j++){if(j==1&&g.w<.5)break;float z=mod((j==0?s:-s)-T*f.y+ph*(j==0?1.:2.7),f.z),b=f.z-z,q=b/f.w;
  if(f.x<.5)k=max(k,(exp(-b/f.w*2.2)*step(b,f.w*3.)+exp(-z*z/(f.w*f.w)*18.))*smoothstep(g.y,0.,d));
  else if(f.x<1.5){float n=abs(fract(q*4.)-.5);k=max(k,step(q,1.)*smoothstep(g.y+.5,g.y-.5,d)*smoothstep(.5,.44,n));}
  else k=max(k,step(q,1.)*smoothstep((g.y+.5)*(1.-.8*(1.-min(1.,q*1.8))),0.,d*.9)+.35*step(1.,q)*exp(-(q-1.)*.7)*smoothstep(g.y,0.,d));}
 k=min(1.,k)*c1.a;c=mix(c,c1.rgb,k);a=max(a,k);O=vec4(c*a,a)*g.z;}`;
/* lights, and small solid things that show where the figure is high enough */
const EA=`precision highp float;precision highp int;precision highp sampler2D;uniform mat4 M;uniform sampler2D D,V;uniform float t,zs,T,sz,fade;uniform vec2 px;
float st;vec2 look(float w){int i=int(w);ivec2 q=ivec2(i%1024,i/1024);vec4 d=texelFetch(D,q,0),v=texelFetch(V,q,0);float u=clamp(t*1.5-d.z*.5,0.,1.);u=u*u*(3.-2.*u);st=v.z;return vec2(mix(d.y,d.x,u)*zs,mix(v.y,v.x,u));}`;
const GV=`#version 300 es
${EA}
layout(location=0)in vec4 p;layout(location=1)in vec2 e;out vec2 q;out float b;flat out float n;
void main(){vec2 h=look(p.w);float on=smoothstep(-.01,.05,h.y-p.z)*st*fade;q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;n=e.x;b=on*(.82+.18*sin(T*(1.+2.*e.x)+e.x*40.));vec4 o=M*vec4(p.x,-p.y,h.x+.5,1.);o.xy+=q*sz*e.y*2./px*o.w;gl_Position=on>.004?o:vec4(2.,2.,2.,1.);}`;
const GF=`#version 300 es
precision highp float;in vec2 q;in float b;flat in float n;uniform vec4 c0,c1;out vec4 O;void main(){float d=length(q);if(d>1.)discard;float k=exp(-d*d*22.),g=pow(1.-d,2.4);vec3 c=mix(c0.rgb,c1.rgb,k);float a=(k+g*c0.a)*b;O=vec4(c*a,a*c1.a);}`;
const TV=`#version 300 es
${EA}
layout(location=0)in vec3 v;layout(location=1)in vec4 n;layout(location=2)in vec4 p;layout(location=3)in vec2 e;uniform int kd;uniform vec3 k0,k1,k2;out vec4 c;
void main(){vec2 h=look(p.w);float on=clamp((h.y-p.z)*9.,0.,1.)*st*fade;if(on<=.003){gl_Position=vec4(2.,2.,2.,1.);return;}
 vec3 a=v,m=n.xyz;float r=(e.x-.5)*.9,z=0.,g=sz*e.y;
 if(kd==1){float f=1.-on;z=f*f*70.;float w=f*9.+sin(T*1.3+e.x*50.)*.05;mat2 R=mat2(cos(w),sin(w),-sin(w),cos(w));a.yz=R*(a.yz-vec2(0.,.12))+vec2(0.,.12);m.yz=R*m.yz;on=min(1.,on*4.);}
 else{on=on*(1.+1.4*(1.-on)*on);if(kd==2&&n.w>1.5){float w=T*(1.6+e.x)+e.x*20.;mat2 R=mat2(cos(w),sin(w),-sin(w),cos(w));a.xz=R*(a.xz-vec2(0.,1.5))+vec2(0.,1.5);}}
 mat2 Q=mat2(cos(r),sin(r),-sin(r),cos(r));a.xy=Q*a.xy;m.xy=Q*m.xy;float l=.62+.38*max(0.,dot(normalize(m),normalize(vec3(-.5,-.62,.75))));vec3 k=n.w<.5?k0:n.w<1.5?k1:k2;if(kd==0&&n.w>.5&&n.w<1.5)k=mix(k,e.x<.33?vec3(.86,.55,.36):e.x<.6?k*.8:k,.5);c=vec4(k*l*(.94+.12*e.x),1.);gl_Position=M*vec4(p.x+a.x*g*on,-p.y+a.y*g*on,h.x+z+a.z*g*on,1.);}`;
const TF2=`#version 300 es
precision mediump float;in vec4 c;out vec4 O;void main(){O=c;}`;
/* pieces that travel: a tile for a seat, a round dot for voters. Ten numbers each: place, height, size, colour, opacity, a random number, how far into its flight it is */
const BV=`#version 300 es
precision highp float;layout(location=0)in vec3 v;layout(location=1)in vec4 n;layout(location=2)in vec4 p;layout(location=3)in vec4 k;layout(location=4)in vec2 e;
uniform mat4 M;uniform float T,th,wv,al;uniform float cl;float ch(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y);}float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(ch(i),ch(i+vec2(1.,0.)),f.x),mix(ch(i+vec2(0.,1.)),ch(i+1.),f.x),f.y);}
float cloud(vec2 w,float T){if(cl<.004)return 1.;vec2 p=w*.0058-vec2(T*.05,-T*.02);return 1.-cl*smoothstep(.46,.7,vn(p)*.6+vn(p*2.1+7.)*.28+vn(p*4.3+3.)*.12);}
uniform int hot;uniform vec4 flood;out vec4 c;out vec2 h;flat out float top;
void main(){if(p.w<.03||k.a*al<.004){gl_Position=vec4(2.,2.,2.,1.);return;}
 vec3 a=vec3(v.xy,v.z*th),m=n.xyz;if(e.y>.001){float w=e.y*(1.2+e.x*1.5),q=e.x*39.,C=cos(w),S=sin(w);vec3 d=vec3(cos(q),sin(q),0.);a=a*C+cross(d,a)*S+d*dot(d,a)*(1.-C);m=m*C+cross(d,m)*S+d*dot(d,m)*(1.-C);}
 float z=p.z+wv*sin(p.x*.021+p.y*.014-T*1.1)*(1.-e.y);bool on=gl_InstanceID==hot;if(on)z+=p.w*.8;
 gl_Position=M*vec4(p.x+a.x*p.w,-(p.y+a.y*p.w),z+a.z*p.w,1.);float l=.5+.5*max(0.,dot(m,vec3(-.447,-.555,.7)))/.7;c=vec4(mix(k.rgb,vec3(1.),on?.25:0.)*l*cloud(p.xy,T),k.a*al);h=v.xy;top=n.w;}`;
const BF2=`#version 300 es
precision highp float;in vec4 c;in vec2 h;flat in float top;uniform vec4 flood;out vec4 O;
void main(){if(flood.a>0.){O=vec4(0.,0.,0.,flood.a*c.a);return;}vec3 k=c.rgb;if(top>.5){vec2 a=abs(h);float d=max(a.x,a.x*.5+a.y*.866)/.866;k=mix(k,vec3(1.),.2*smoothstep(.76,.86,d)*(1.-smoothstep(.9,1.,d)));}O=vec4(k*c.a,c.a);}`;
const DV2=`#version 300 es
precision highp float;layout(location=2)in vec4 p;layout(location=3)in vec4 k;uniform mat4 M;uniform vec2 pr;uniform float al;out vec4 c;out vec2 q;
void main(){q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;vec4 o=M*vec4(p.x,-p.y,p.z,1.);o.xy+=q*p.w*pr;c=vec4(k.rgb,k.a*al);gl_Position=p.w<.03||c.a<.004?vec4(2.,2.,2.,1.):o;}`;
const DF2=`#version 300 es
precision highp float;in vec4 c;in vec2 q;out vec4 O;void main(){float d=length(q),w=max(.02,fwidth(d)),a=c.a*(1.-smoothstep(1.-w*1.3,1.,d));O=vec4(c.rgb*a,a);}`;
const QV=`#version 300 es
void main(){gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);}`;
const QF=`#version 300 es
precision mediump float;uniform float a;out vec4 O;void main(){O=vec4(0.,0.,0.,a);}`;
/* the ground: a sheet that knows how far each point is from land */
const SV=`#version 300 es
precision highp float;uniform mat4 M;uniform vec4 B;out vec2 w,u;void main(){u=vec2(gl_VertexID&1,gl_VertexID>>1);w=mix(B.xy,B.zw,u);gl_Position=M*vec4(w.x,-w.y,0.,1.);}`;
const SF=`#version 300 es
precision highp float;precision highp sampler2D;in vec2 w,u;uniform sampler2D D;uniform vec4 land,wave,geo;uniform float T,Tc,sp,al,gr;out vec4 O;
uniform float cl;float ch(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y);}float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(ch(i),ch(i+vec2(1.,0.)),f.x),mix(ch(i+vec2(0.,1.)),ch(i+1.),f.x),f.y);}
float cloud(vec2 w,float T){if(cl<.004)return 1.;vec2 p=w*.0058-vec2(T*.05,-T*.02);return 1.-cl*smoothstep(.46,.7,vn(p)*.6+vn(p*2.1+7.)*.28+vn(p*4.3+3.)*.12);}
float ln(float x,float t){return 1.-smoothstep(.3,1.,abs(fract(x+.5)-.5)/max(fwidth(x),1e-6)/t);}
void main(){float s=texture(D,u).r,f=length(fwidth(w))*.7,d=max(s,0.)/sp,z=sqrt(1.+1.15*d),p=1.9*(z-1.),lw=f*1.0925/z/sp;
 float a=(1.-smoothstep(.45,1.25,abs(fract(p-T)-.5)/lw))*smoothstep(.05,.6,p)*(1.-smoothstep(1.7,4.3,p))*(1.-smoothstep(.2,.42,lw));
 a*=.7+.3*sin(w.x*.031+w.y*.02+T*2.3)*sin(w.y*.037-w.x*.012-T*1.9);
 float L=smoothstep(.6,-.6,s/f),e=(1.-smoothstep(.4,1.3,abs(s)/f))*.55;
 float g=gr<.01?0.:gr*max(ln((w.x/geo.x+geo.y)/5.,1.),ln(degrees(2.*atan(exp(geo.z-w.y/geo.w))-1.57079633)/5.,1.));
 vec2 k=abs(u*2.-1.);vec4 c=vec4(wave.rgb,1.)*max(a*wave.a*(1.-L),e*wave.a);vec4 n=vec4(land.rgb,1.)*land.a*L;c=c+n*(1.-c.a);c+=vec4(wave.rgb,1.)*g*(1.-c.a*.6)*wave.a;
 c+=vec4(wave.rgb*.55,1.)*(1.-cloud(w,Tc))*.42*(1.-c.a);O=c*al*(1.-smoothstep(.7,1.,max(k.x,k.y)));}`;
/* the little shapes: corners, then the way each side faces and its colour number */
const SHP=(()=>{const T=[],q=(a,b,c,d,n,k)=>{for(const p of[a,b,c,a,c,d])T.push(...p,...n,k)},t=(a,b,c,n,k)=>{for(const p of[a,b,c])T.push(...p,...n,k)},out={},end=n=>{out[n]=new Float32Array(T);T.length=0};
 const x=.42,y=.33,h=.56,g=.86,o=.46;q([-x,-y,0],[x,-y,0],[x,-y,h],[-x,-y,h],[0,-1,0],0);q([x,-y,0],[x,y,0],[x,y,h],[x,-y,h],[1,0,0],0);q([x,y,0],[-x,y,0],[-x,y,h],[x,y,h],[0,1,0],0);q([-x,y,0],[-x,-y,0],[-x,-y,h],[-x,y,h],[-1,0,0],0);t([x,-y,h],[x,y,h],[x,0,g],[1,0,0],0);t([-x,y,h],[-x,-y,h],[-x,0,g],[-1,0,0],0);
 q([-o,-.39,h-.05],[o,-.39,h-.05],[o,0,g+.03],[-o,0,g+.03],[0,-.6,.8],1);q([o,.39,h-.05],[-o,.39,h-.05],[-o,0,g+.03],[o,0,g+.03],[0,.6,.8],1);q([-.1,-y-.012,0],[.1,-y-.012,0],[.1,-y-.012,.34],[-.1,-y-.012,.34],[0,-1,.4],2);end('house');
 const N=16,R=.5,H=.2;for(let i=0;i<N;i++){const a=i/N*Math.PI*2,b=(i+1)/N*Math.PI*2,A=[Math.cos(a)*R,Math.sin(a)*R],B=[Math.cos(b)*R,Math.sin(b)*R],u=.74;q([...A,0],[...B,0],[...B,H],[...A,H],[Math.cos((a+b)/2),Math.sin((a+b)/2),.1],1);q([A[0]*u,A[1]*u,H],[...A,H],[...B,H],[B[0]*u,B[1]*u,H],[0,0,1],2);t([0,0,H-.02],[A[0]*u,A[1]*u,H-.02],[B[0]*u,B[1]*u,H-.02],[0,0,1],0)}end('coin');
 const w=.045;q([-w,-w,0],[w,-w,0],[w*.5,0,1.5],[-w*.5,0,1.5],[0,-1,.3],0);q([w,-w,0],[w,w,0],[w*.5,0,1.5],[w*.5,0,1.5],[1,0,.3],0);q([-w,w,0],[-w,-w,0],[-w*.5,0,1.5],[-w*.5,0,1.5],[-1,0,.3],0);for(let i=0;i<3;i++){const a=i*2.0944,c=Math.cos(a),s=Math.sin(a),L=.78,m=.085,P=(u,v)=>[c*u-s*v,-.07,1.5+s*u+c*v];t(P(0,-m*.5),P(L*.25,-m),P(L,0),[0,-1,.4],2);t(P(0,-m*.5),P(L,0),P(L*.2,m*.5),[0,-1,.4],2)}end('mill');{const P=i=>[Math.cos(Math.PI/6+i*Math.PI/3),Math.sin(Math.PI/6+i*Math.PI/3)];for(let i=1;i<5;i++)t([...P(0),1],[...P(i),1],[...P(i+1),1],[0,0,1],1);for(let i=0;i<6;i++){const a=P(i),b=P(i+1),m=(i+1)*Math.PI/3;q([...a,0],[...b,0],[...b,1],[...a,1],[Math.cos(m),Math.sin(m),0],0)}}end('hex');return out})();
const mul=(a,b)=>{const o=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++)o[j*4+i]=a[i]*b[j*4]+a[4+i]*b[j*4+1]+a[8+i]*b[j*4+2]+a[12+i]*b[j*4+3];return o};
/* thin and round every shared border once, so neighbours still fit together */
const round=(P,q)=>{const n=P.length;if(n<3)return P;const o=[P[0]];for(let i=1;i<n-1;i++){const[x,y]=P[i],[a,b]=P[i-1],[c,d]=P[i+1];if(Math.hypot(a+c-2*x,b+d-2*y)<q*8)o.push(P[i]);else o.push([x*.75+a*.25,y*.75+b*.25],[x*.75+c*.25,y*.75+d*.25])}o.push(P[n-1]);return o};
function*thinG(t,proj,tol){const sc=t.transform,arcs=[],one=a=>{let x=0,y=0;const P=a.map(p=>{if(sc){x+=p[0];y+=p[1];return proj(x*sc.scale[0]+sc.translate[0],y*sc.scale[1]+sc.translate[1])}return proj(p[0],p[1])}),n=P.length;if(n<3)return P;
  const keep=new Uint8Array(n),st=[[0,n-1]];keep[0]=keep[n-1]=1;if(P[0][0]==P[n-1][0]&&P[0][1]==P[n-1][1]){let b=0,m=0;for(let i=1;i<n-1;i++){const e=(P[i][0]-P[0][0])**2+(P[i][1]-P[0][1])**2;if(e>b){b=e;m=i}}if(!m)return P;keep[m]=1;st[0]=[0,m];st.push([m,n-1])}
  while(st.length){const[i,j]=st.pop(),[ax,ay]=P[i],dx=P[j][0]-ax,dy=P[j][1]-ay,l=dx*dx+dy*dy;let b=tol*tol,m=0;for(let q=i+1;q<j;q++){let ex=P[q][0]-ax,ey=P[q][1]-ay;const u=l?Math.max(0,Math.min(1,(ex*dx+ey*dy)/l)):0;ex-=u*dx;ey-=u*dy;const e=ex*ex+ey*ey;if(e>b){b=e;m=q}}if(m){keep[m]=1;st.push([i,m],[m,j])}}
  return round(P.filter((_,i)=>keep[i]),tol*1.1)};for(let i=0;i<t.arcs.length;i++){arcs.push(one(t.arcs[i]));if(!(i&31))yield}return{type:'Topology',arcs,objects:t.objects}}
const full=g=>{for(;;){const n=g.next();if(n.done)return n.value}},thin=(...a)=>full(thinG(...a));
const area=r=>{let s=0;for(let i=0,j=r.length-1;i<r.length;j=i++)s+=(r[j][0]-r[i][0])*(r[j][1]+r[i][1]);return s/2};
window.Relief=function(cv){
 const gl=cv.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:true,stencil:true,powerPreference:'high-performance'});if(!gl)return null;
 const sh=(k,s)=>{const o=gl.createShader(k);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o},P=gl.createProgram();
 gl.attachShader(P,sh(gl.VERTEX_SHADER,VS));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(P));gl.useProgram(P);
 const U={};for(const k of'G gz M t zs hv dl hop hot hots sel pin line edge rim mari D A B V pick flood lw lc s0 s1 T cell hub sc'.split(' '))U[k]=gl.getUniformLocation(P,k);gl.uniform1i(U.D,0);gl.uniform1i(U.A,1);gl.uniform1i(U.B,2);gl.uniform1i(U.V,3);gl.uniform1i(U.G,6);
 const PG={},prog=(k,v,f)=>{if(PG[k])return PG[k];const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,v));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,f));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const u={};for(let i=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS)-1;i>=0;i--){const n=gl.getActiveUniform(p,i).name;u[n]=gl.getUniformLocation(p,n)}gl.useProgram(p);if(u.D)gl.uniform1i(u.D,0);if(u.V)gl.uniform1i(u.V,3);return PG[k]={p,u}};
 const tex=()=>{const x=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,x);for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);return x},TD=tex(),TA=tex(),TB=tex(),TV0=tex();
 const pf=gl.createFramebuffer(),pr=gl.createRenderbuffer(),pd=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,pr);gl.renderbufferStorage(gl.RENDERBUFFER,gl.RGBA8,1,1);gl.bindRenderbuffer(gl.RENDERBUFFER,pd);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,1,1);gl.bindFramebuffer(gl.FRAMEBUFFER,pf);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,pr);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,pd);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 const FOV=28*Math.PI/180,TF=Math.tan(FOV/2),R={cam:{x:500,y:545,k:1,az:0,tilt:0},W:1,H:1,t:1,dl:.5,hop:0,gz:[0,0,0],zs:60,hot:-1,hots:-1,hv:0,sel:-1,pin:-1,shadow:.16,ink:[0,0,0],rim:[0,0,0],mari:[1,.6,.2],T:0,s0:0,s1:0,cell:8,hub:[330,330],sc:[1,1,1,.3],over:[],only:-1,tide:0,cl:0,sa:0,sp:7,gr:0,gl:[1,1,1,.5],gw:[.2,.4,.5,.5],geo:[33.783784,68,0,1935.6587],fade:1,bs:[]};let mesh=null,N=0,rows=1,d1=null,c1=null,cb=null,v1=null,lost=false,lin=[];
 const vao=d=>{const v=gl.createVertexArray(),b=gl.createBuffer();gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,16,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.BYTE,true,16,8);gl.enableVertexAttribArray(2);gl.vertexAttribIPointer(2,1,gl.UNSIGNED_INT,16,12);return[v,b]};
 cv.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;R.onlost&&R.onlost()});
 /* polys: one entry per area, each a list of polygons in map units; grp: which state an area is in */
 let job=0;R.build=(polys,grp)=>{job++;full(bld(polys,grp))};
 /* the same work, a little at a time; given up if another map is asked for meanwhile */
 R.slow=async(polys,grp,br)=>{const me=++job,g=bld(polys,grp);for(;;){if(me!=job||lost)return false;if(g.next().done)return true;await br()}};
 function*bld(polys,grp){const vt=[],ix=[],ln=[],two=[new Map,new Map];let nv=0;const V=(x,y,nx,ny,nz,z,i)=>{vt.push(x,y,nx,ny,nz,z,i);return nv++},key=(a,b)=>{const p=a[0]*4096+a[1],q=b[0]*4096+b[1];return p<q?p+'_'+q:q+'_'+p};/* groups from 100 up are a second set of areas on the same ground */
  for(let i=0;i<polys.length;i++){const M=polys[i],own=two[grp[i]>=100?1:0];if(!(i&15))yield;for(const G of M)for(const r of G)for(let j=1;j<r.length;j++){const k=key(r[j-1],r[j]),o=own.get(k);own.set(k,o===undefined?grp[i]:o===grp[i]?-2:-1)}}
  for(let i=0;i<polys.length;i++){const M=polys[i],own=two[grp[i]>=100?1:0];if(!(i&7))yield;for(const G of M){const g=G.filter((r,j)=>r.length>3);if(!g.length||g[0]!==G[0])continue;const flat=[],holes=[];g.forEach((r,j)=>{if(j)holes.push(flat.length/2);for(let q=0;q<r.length-1;q++)flat.push(r[q][0],r[q][1])});const T=(earcut.default||earcut)(flat,holes),b=nv;for(let q=0;q<flat.length;q+=2)V(flat[q],flat[q+1],0,0,1,1,i);for(let q=0;q<T.length;q+=3){const[a,c,d]=[T[q]*2,T[q+1]*2,T[q+2]*2],w=(flat[c]-flat[a])*(flat[d+1]-flat[a+1])-(flat[d]-flat[a])*(flat[c+1]-flat[a+1]);w<0?ix.push(b+T[q],b+T[q+1],b+T[q+2]):ix.push(b+T[q],b+T[q+2],b+T[q+1])}
    g.forEach((r,j)=>{const f=(area(r)>0)==(j==0)?1:-1,m=r.length-1,Z=[];for(let q=1;q<=m;q++){const dx=(r[q][0]-r[q-1][0])*f,dy=(r[q][1]-r[q-1][1])*f,l=Math.hypot(dx,dy);Z[q]=l?[dy/l,dx/l]:Z[q-1]||[1,0]}
     const mid=(q,w)=>{const a=Z[q],b=Z[w],d=a[0]*b[0]+a[1]*b[1];if(d<.35)return a;const x=a[0]+b[0],y=a[1]+b[1],l=Math.hypot(x,y)||1;return[x/l,y/l]};
     for(let q=1;q<=m;q++){const P0=mid(q,q>1?q-1:m),P1=mid(q,q<m?q+1:1),A=f>0?r[q-1]:r[q],B=f>0?r[q]:r[q-1],nA=f>0?P0:P1,nB=f>0?P1:P0;if(A[0]==B[0]&&A[1]==B[1])continue;const a=V(A[0],A[1],nA[0],nA[1],0,0,i),c=V(B[0],B[1],nB[0],nB[1],0,0,i),d=V(B[0],B[1],nB[0],nB[1],0,1,i),e=V(A[0],A[1],nA[0],nA[1],0,1,i);ix.push(a,d,c,a,e,d);const o=own.get(key(r[q-1],r[q]))==-2?0:1;ln.push([A,B,o,i])}})}}yield;
  const buf=(n,fill)=>{const b=new ArrayBuffer(n*16),f=new Float32Array(b),s=new Int8Array(b),u=new Uint32Array(b);fill(f,s,u);return b},data=buf(nv,(f,s,u)=>{for(let i=0;i<nv;i++){const p=i*7;f[i*4]=vt[p];f[i*4+1]=vt[p+1];for(let j=0;j<4;j++)s[i*16+8+j]=Math.round(vt[p+2+j]*127);u[i*4+3]=vt[p+6]}}),lines=buf(ln.length*2,(f,s,u)=>ln.forEach(([A,B,o,i],q)=>[A,B].forEach((p,j)=>{const v=q*2+j;f[v*4]=p[0];f[v*4+1]=p[1];s[v*16+8]=o*127;s[v*16+11]=127;u[v*4+3]=i})));
  if(mesh){gl.deleteVertexArray(mesh.v);gl.deleteVertexArray(mesh.l);mesh.b.forEach(x=>gl.deleteBuffer(x))}
  const[v,b]=vao(data),e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(ix),gl.STATIC_DRAW);const[l,lb]=vao(lines);gl.bindVertexArray(null);
  mesh={v,l,n:ix.length,m:ln.length*2,b:[b,e,lb]};N=polys.length;rows=Math.ceil(N/1024)||1;d1=c1=cb=v1=null;R.size=[nv,ix.length/3]};
 /* lines laid over the blocks: [segments as x0,y0,x1,y1,area, colour, half width in pixels] */
 R.lines=Q=>{for(const o of lin){gl.deleteVertexArray(o.v);gl.deleteBuffer(o.b);gl.deleteBuffer(o.e)}lin=(Q||[]).filter(q=>q[0].length).map(([S,c,w])=>{const n=S.length/5,B=new ArrayBuffer(n*64),f=new Float32Array(B),s=new Int8Array(B),u=new Uint32Array(B),x=new Uint32Array(n*6);
  for(let q=0,p=0;q<n;q++,p+=5){const dx=S[p+2]-S[p],dy=S[p+3]-S[p+1],l=Math.hypot(dx,dy)||1,nx=Math.round(-dy/l*127),ny=Math.round(dx/l*127),o=q*4;for(let j=0;j<4;j++){const v=o+j,g=j&1?-1:1,e=j>1?2:0;f[v*4]=S[p+e];f[v*4+1]=S[p+e+1];s[v*16+8]=nx*g;s[v*16+9]=ny*g;s[v*16+11]=127;u[v*4+3]=S[p+4]}x.set([o,o+1,o+2,o+2,o+1,o+3],q*6)}
  const[v,b]=vao(B),e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,x,gl.STATIC_DRAW);gl.bindVertexArray(null);return{v,b,e,n:n*6,c,w}})};
 /* a new set of heights (0 to 1) and colours; the old ones are kept to move from */
 R.set=(h,col,delay,grp,flat,val,show)=>{const g=new Float32Array(rows*4096);for(let i=0;i<N;i++){g[i*4]=val?val[i]||0:h[i];g[i*4+1]=v1?R.val(i):0;g[i*4+2]=show?+show[i]:1}const f=new Float32Array(rows*4096),c=new Uint8Array(rows*4096);let c0=c1||c;if(c1&&cb&&R.t<1){c0=new Uint8Array(rows*4096);for(let i=0;i<N;i++){const u=ease(i);const x=i*4,p=cb[x+3],n=c1[x+3];for(let j=x;j<x+4;j++)c0[j]=!n?u<.985||j<x+3?cb[j]:0:!p?u>.015||j<x+3?c1[j]:0:cb[j]+(c1[j]-cb[j])*u}}cb=c0;for(let i=0;i<N;i++){f[i*4]=h[i];f[i*4+1]=flat||!d1?0:R.high(i);f[i*4+2]=delay?delay[i]:0;f[i*4+3]=grp[i];c.set(col[i],i*4)}
  d1=f;const up=(u,x,fi,ty,d)=>{gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,x);gl.texImage2D(gl.TEXTURE_2D,0,fi,1024,rows,0,gl.RGBA,ty,d)};up(0,TD,gl.RGBA32F,gl.FLOAT,f);up(1,TA,gl.RGBA8,gl.UNSIGNED_BYTE,c);up(2,TB,gl.RGBA8,gl.UNSIGNED_BYTE,c0);up(3,TV0,gl.RGBA32F,gl.FLOAT,g);c1=c;v1=g;R.s0=R.s1;R.t=0};
 let TG=null;R.glass=col=>{const c=new Uint8Array(rows*4096);for(let i=0;i<N;i++)c.set(col[i],i*4);gl.activeTexture(gl.TEXTURE6);TG??=tex();gl.bindTexture(gl.TEXTURE_2D,TG);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1024,rows,0,gl.RGBA,gl.UNSIGNED_BYTE,c)};
 const ease=i=>{let u=Math.max(0,Math.min(1,R.t*(1+R.dl)-d1[i*4+2]*R.dl));return u*u*(3-2*u)};R.val=i=>{const u=ease(i);return v1[i*4+1]*(1-u)+v1[i*4]*u};
 R.high=i=>{if(!d1)return 0;const u=ease(i);return d1[i*4+1]*(1-u)+d1[i*4]*u};
 const mat=()=>{const{x,y,k,az,tilt}=R.cam,D=R.H/(2*k*TF),n=D*.08,f=D*4+4000,q=1/TF,c=Math.cos(az),s=Math.sin(az),a=Math.cos(tilt),b=Math.sin(tilt);
  const P=new Float32Array([q*R.H/R.W,0,0,0,0,q,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0]),X=new Float32Array([1,0,0,0,0,a,-b,0,0,b,a,0,0,0,-D,1]),Z=new Float32Array([c,s,0,0,-s,c,0,0,0,0,1,0,0,0,0,1]),T=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,-x,y,0,1]);return mul(P,mul(X,mul(Z,T)))};
 R.at=(x,y,h=0)=>{const m=R.m||mat(),z=h*R.zs,Y=-y,w=m[3]*x+m[7]*Y+m[11]*z+m[15];return[(((m[0]*x+m[4]*Y+m[8]*z+m[12])/w)+1)*R.W/2,(1-(m[1]*x+m[5]*Y+m[9]*z+m[13])/w)*R.H/2,w]};
 /* the same for a view that is not on the screen yet */
 R.from=c=>{const k=R.cam;R.cam=c;const m=mat();R.cam=k;return(x,y,h=0)=>{const z=h*R.zs,Y=-y,w=m[3]*x+m[7]*Y+m[11]*z+m[15];return[(((m[0]*x+m[4]*Y+m[8]*z+m[12])/w)+1)*R.W/2,(1-(m[1]*x+m[5]*Y+m[9]*z+m[13])/w)*R.H/2]}};
 /* the point of the ground under a point of the screen */
 R.ground=(sx,sy,q=R.cam)=>{const F=R.H/2/TF,D=F/q.k,c=Math.cos(q.az),e=Math.sin(q.az),a=Math.cos(q.tilt),b=Math.sin(q.tilt),u=(sx-R.W/2)/F,v=(R.H/2-sy)/F,d=a-b*v;if(d<.06)return null;const l=a*D/d,X=u*l,Y=v*l/a;return[q.x+c*X+e*Y,q.y+e*X-c*Y]};
 /* routes: [points as x,y,z with a state number each, ...]; places: x,y,rank,area,random,size */
 const arr=(L,d,inst)=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);const st=L.reduce((s,x)=>s+x[1],0)*4;let o=0;for(const[l,n]of L){gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,st,o);if(inst)gl.vertexAttribDivisor(l,1);o+=n*4}return b};
 R.route=Q=>{let n=0;for(const q of Q)n+=q.length/4-1;const d=new Float32Array(n*10);let o=0;Q.forEach((q,j)=>{let s=0;const ph=(j*.618034%1)*400;for(let i=4;i<q.length;i+=4){const l=Math.hypot(q[i]-q[i-4],q[i+1]-q[i-3],q[i+2]-q[i-2]);d.set([q[i-4],q[i-3],q[i-2],q[i],q[i+1],q[i+2],s,s+l,ph,q[i+3]],o);o+=10;s+=l}});const v=gl.createVertexArray();gl.bindVertexArray(v);const b=arr([[0,3],[1,3],[2,4]],d,1);gl.bindVertexArray(null);return{k:'route',v,b:[b],n}};
 R.place=(Q,shape)=>{const v=gl.createVertexArray();gl.bindVertexArray(v);const b=[];let m=4;if(shape){const S=SHP[shape];m=S.length/7;b.push(arr([[0,3],[1,4]],S,0),arr([[2,4],[3,2]],new Float32Array(Q),1))}else b.push(arr([[0,4],[1,2]],new Float32Array(Q),1));gl.bindVertexArray(null);return{k:shape?'solid':'glow',v,b,n:Q.length/6,m,sh:shape}};
 R.drop=o=>{if(o&&o.v&&!lost){gl.deleteVertexArray(o.v);o.b.forEach(x=>gl.deleteBuffer(x))}};
 const over=m=>{for(const o of R.over){if(!(o.a>.004)||!o.b||!o.b.n)continue;const b=o.b;if(b.k=='route'){const{p,u}=prog('r',LV,LF);gl.useProgram(p);gl.uniformMatrix4fv(u.M,false,m);gl.uniform2f(u.px,R.W,R.H);gl.uniform2fv(u.hub,o.hub||R.hub);gl.uniform1f(u.W,Math.max(o.w0,o.w1)+1);gl.uniform1f(u.zb,o.z??0);gl.uniform1f(u.only,R.only);gl.uniform1f(u.T,R.T);gl.uniform1f(u.rv,o.rv??1e5);gl.uniform4fv(u.c0,o.c0);gl.uniform4fv(u.c1,o.c1);gl.uniform4f(u.f,o.kd||0,o.sp,o.gap,o.len);gl.uniform4f(u.g,o.w0,o.w1,o.a,o.two?1:0);gl.enable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.bindVertexArray(b.v);gl.drawArraysInstanced(gl.TRIANGLES,0,6,b.n)}
   else{const S=b.k=='solid',{p,u}=S?prog('s',TV,TF2):prog('g',GV,GF);gl.useProgram(p);gl.uniformMatrix4fv(u.M,false,m);gl.uniform1f(u.t,R.t);gl.uniform1f(u.zs,R.zs);gl.uniform1f(u.T,R.T);gl.uniform1f(u.sz,o.sz);gl.uniform1f(u.fade,o.a);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.bindVertexArray(b.v);
    if(S){gl.uniform1i(u.kd,b.sh=='coin'?1:b.sh=='mill'?2:0);gl.uniform3fv(u.k0,o.k[0]);gl.uniform3fv(u.k1,o.k[1]);gl.uniform3fv(u.k2,o.k[2]);gl.depthMask(true);gl.drawArraysInstanced(gl.TRIANGLES,0,b.m,b.n)}
    else{gl.uniform2f(u.px,R.W,R.H);gl.uniform4fv(u.c0,o.c0);gl.uniform4fv(u.c1,o.c1);gl.disable(gl.DEPTH_TEST);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,b.n)}}}
  gl.depthMask(true);gl.enable(gl.CULL_FACE);gl.useProgram(P)};
 /* a set of travelling pieces, and its numbers for this moment */
 R.bits=k=>{const v=gl.createVertexArray();gl.bindVertexArray(v);const S=SHP.hex,b=[];if(k!='dot')b.push(arr([[0,3],[1,4]],S,0));const q=arr([[2,4],[3,4],[4,2]],new Float32Array(10),1);b.push(q);gl.bindVertexArray(null);const o={k,v,b,q,n:0,m:S.length/7,a:1,th:.5,wv:0,sh:.16,hot:-1};R.bs.push(o);return o};
 R.fill=(o,d,n)=>{gl.bindBuffer(gl.ARRAY_BUFFER,o.q);gl.bufferData(gl.ARRAY_BUFFER,d.subarray(0,n*10),gl.DYNAMIC_DRAW);o.n=n};
 const SHD=new Float32Array([1,0,0,0,0,1,0,0,.75,-.55,0,0,0,0,0,1]);
 const bits=(m,b)=>{const D=b.k=='dot',{p,u}=D?prog('d',DV2,DF2):prog('b',BV,BF2);gl.useProgram(p);gl.bindVertexArray(b.v);gl.uniform1f(u.al,b.a);gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);
  if(D){gl.uniformMatrix4fv(u.M,false,m);gl.uniform2f(u.pr,R.H/R.W/TF,1/TF);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,b.n)}
  else{gl.uniform1f(u.T,R.T);gl.uniform1f(u.cl,R.cl);gl.uniform1f(u.wv,b.wv);gl.uniform1f(u.th,b.th);gl.uniform1i(u.hot,b.hot);if(b.sh>.004){gl.clear(gl.STENCIL_BUFFER_BIT);gl.enable(gl.STENCIL_TEST);gl.stencilFunc(gl.EQUAL,0,255);gl.stencilOp(gl.KEEP,gl.KEEP,gl.INCR);gl.uniformMatrix4fv(u.M,false,mul(m,SHD));gl.uniform4f(u.flood,0,0,0,b.sh);gl.drawArraysInstanced(gl.TRIANGLES,0,b.m,b.n);gl.disable(gl.STENCIL_TEST)}
   gl.uniform4f(u.flood,0,0,0,0);gl.uniformMatrix4fv(u.M,false,m);gl.depthMask(true);gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.drawArraysInstanced(gl.TRIANGLES,0,b.m,b.n)}
  gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.useProgram(P)};
 const dim=a=>{const{p,u}=prog('q',QV,QF);gl.useProgram(p);gl.uniform1f(u.a,a);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.blendFunc(gl.ZERO,gl.SRC_ALPHA);gl.bindVertexArray(null);gl.drawArrays(gl.TRIANGLES,0,3);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.useProgram(P)};
 const pass=()=>{gl.bindVertexArray(mesh.v);gl.drawElements(gl.TRIANGLES,mesh.n,gl.UNSIGNED_INT,0)};
 R.draw=()=>{if(!mesh||!d1||lost)return;const m=R.m=mat();gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT|gl.STENCIL_BUFFER_BIT);gl.uniform1f(U.t,R.t);gl.uniform1f(U.zs,R.zs);gl.uniform1f(U.dl,R.dl);gl.uniform1f(U.hop,R.hop);gl.uniform3fv(U.gz,TG?R.gz:[0,0,0]);gl.uniform1f(U.hv,R.hv);gl.uniform1i(U.hot,R.hot);gl.uniform1i(U.hots,R.hots);gl.uniform1i(U.sel,R.sel);gl.uniform1i(U.pin,R.pin);gl.uniform3fv(U.edge,R.ink);gl.uniform3fv(U.rim,R.rim);gl.uniform3fv(U.mari,R.mari);gl.uniform1i(U.line,0);gl.uniform1i(U.pick,0);gl.uniform1i(U.s0,R.s0);gl.uniform1i(U.s1,R.s1);gl.uniform1f(U.T,R.T);gl.uniform1f(U.cl,R.cl);gl.uniform1f(U.cell,R.cell);gl.uniform2fv(U.hub,R.hub);gl.uniform4fv(U.sc,R.sc);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);if(SM&&R.sa>.004)sea(m);
  /* shadow on the ground */
  if(R.shadow){const S=new Float32Array([1,0,0,0,0,1,0,0,.75,-.55,0,0,0,0,0,1]);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.enable(gl.STENCIL_TEST);gl.stencilFunc(gl.EQUAL,0,255);gl.stencilOp(gl.KEEP,gl.KEEP,gl.INCR);gl.uniformMatrix4fv(U.M,false,mul(m,S));gl.uniform4f(U.flood,0,0,0,R.shadow);pass();gl.disable(gl.STENCIL_TEST);gl.uniform4f(U.flood,0,0,0,0)}
  gl.uniformMatrix4fv(U.M,false,m);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.enable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1);pass();gl.disable(gl.POLYGON_OFFSET_FILL);gl.uniform1i(U.line,1);gl.bindVertexArray(mesh.l);gl.depthMask(false);gl.drawArrays(gl.LINES,0,mesh.m);
  if(lin.length){gl.uniform1i(U.line,2);gl.disable(gl.CULL_FACE);for(const o of lin){gl.uniform4fv(U.lc,o.c);gl.uniform1f(U.lw,o.w/R.cam.k);gl.bindVertexArray(o.v);gl.drawElements(gl.TRIANGLES,o.n,gl.UNSIGNED_INT,0)}gl.enable(gl.CULL_FACE)}gl.uniform1i(U.line,0);gl.depthMask(true);if(R.over.length)over(m);if(R.fade<.997)dim(R.fade);for(const b of R.bs)if(b.n&&b.a>.004)bits(m,b)};
 R.pick=(x,y)=>{if(!mesh||!d1||lost)return-1;const r=cv.width/R.W;gl.bindFramebuffer(gl.FRAMEBUFFER,pf);gl.viewport(-Math.round(x*r),-Math.round(cv.height-y*r),cv.width,cv.height);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniformMatrix4fv(U.M,false,mat());gl.uniform1i(U.line,0);gl.uniform1i(U.pick,1);gl.uniform1f(U.hv,0);gl.uniform1i(U.pin,-1);pass();gl.uniform1i(U.pick,0);const b=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,b);gl.bindFramebuffer(gl.FRAMEBUFFER,null);return b[0]+b[1]*256+b[2]*65536-1};
 R.resize=(w,h,r)=>{R.W=w;R.H=h;cv.width=Math.round(w*r);cv.height=Math.round(h*r)};/* sheet: distances in map units, more than 0 at sea; box: the corners it covers */
 let SM=null;R.sea=(d,n,box)=>{if(lost)return;const x=gl.createTexture();gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,x);for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);gl.texImage2D(gl.TEXTURE_2D,0,gl.R16F,n,n,0,gl.RED,gl.FLOAT,d);SM={x,box};R.sa=0};R.wet=()=>!!SM;
 const sea=m=>{const{p,u}=prog('w',SV,SF);gl.useProgram(p);gl.uniform1i(u.D,4);gl.uniformMatrix4fv(u.M,false,m);gl.uniform4fv(u.B,SM.box);gl.uniform4fv(u.land,R.gl);gl.uniform4fv(u.wave,R.gw);gl.uniform4fv(u.geo,R.geo);gl.uniform1f(u.T,R.tide);gl.uniform1f(u.Tc,R.T);gl.uniform1f(u.cl,R.cl);gl.uniform1f(u.sp,R.sp/R.cam.k);gl.uniform1f(u.al,R.sa);gl.uniform1f(u.gr,R.gr);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.bindVertexArray(null);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.useProgram(P)};R.free=()=>{const x=gl.getExtension('WEBGL_lose_context');lost=true;x&&x.loseContext()};
 return R};
Relief.thin=thin;window.Relief.thinG=thinG;window.Relief.full=full})();

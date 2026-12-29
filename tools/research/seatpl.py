# villages and towns of every assembly seat with people and homes of 2011 -> b/p/<st>.bin (one gzip block a seat) and b/p/i.json
import pickle,pandas as pd,numpy as np,json,gzip,collections,os,shutil,math
B='work/';R='./';O=R+'b/p/';shutil.rmtree(O,ignore_errors=True);os.makedirs(O)
P=pd.read_pickle('places.pkl');xy=pickle.load(open('pos.pkl','rb'));pt=pickle.load(open(B+'out/pt.pkl','rb'));cen=pickle.load(open(B+'out/cen.pkl','rb'));print([c for c in cen.columns][:40])
tp=P.tv.map(cen.tp).fillna(0).astype(float).values;hh=P.tv.map(cen.hh).fillna(0).astype(float).values;hh=np.where(tp>0,hh*np.minimum(1,P.p.values/np.maximum(tp,1)),0)
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:np.log(np.tan(np.pi/4+y*rad/2));y0=my(37.3);X=np.nan_to_num((xy[:,0]-68)*rad*sc*100);Y=np.nan_to_num((y0-my(xy[:,1].astype(float)))*sc*100)
S=collections.defaultdict(list);seen=set()
for i,(d,ix,n,t,p,tv) in enumerate(zip(P.d,P.ix,P.n,P.t,P.p,P.tv)):
    if tv in seen:continue
    seen.add(tv)
    W=sum(w for _,w in pt.get(tv,()));m=collections.Counter()
    for a,w in pt.get(tv,()):m[a]+=w/max(1,W)
    for a,w in m.items():S[a].append((d,ix,n,int(t),int(round(p*w)),int(round(hh[i]*w)),int(round(X[i])),int(round(Y[i])),round(w*100)))
print(len(S),'homes in all',hh.sum());I={};by=collections.defaultdict(list)
for a in S:by[a[:2]].append(a)
tot=0
for s,L in by.items():
    b=b''
    for a in sorted(L,key=lambda a:int(a[3:])):
        q=sorted(S[a],key=lambda r:-r[4]);D=sorted({r[0] for r in q});o={'d':D,'n':'|'.join(r[2].replace('|','/') for r in q),'w':[D.index(r[0]) for r in q],'i':[r[1] for r in q],'t':''.join(str(r[3]) for r in q),'p':[r[4] for r in q],'h':[r[5] for r in q],'x':[r[6] for r in q],'y':[r[7] for r in q],'s':{str(j):r[8] for j,r in enumerate(q) if r[8]<99}}
        z=gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0);I[a]=[len(b),len(b)+len(z)];b+=z
    open(O+s+'.bin','wb').write(b);tot+=len(b)
json.dump(I,open(O+'i.json','w'),separators=(',',':'));print('MB',tot/1e6,os.path.getsize(O+'i.json'),{a:sum(r[5] for r in S[a]) for a in('br-40','dl-1','mh-173')})

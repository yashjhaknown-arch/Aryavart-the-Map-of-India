# both houses were elected on the same day in the same booths: the booths of the state election take name and place from the Lok Sabha set,
# booth number by booth number. A seat is taken only if the votes agree: samebooth.py 2019v od [2019]
import pickle,json,glob,sys,re,collections
import numpy as np
R='work/booth/';K,st=sys.argv[1:3];Y=sys.argv[3] if len(sys.argv)>3 else K[:4]
M={}
for f in glob.glob(R+'map2_*.json'):M.update(json.load(open(f)))
V=pickle.load(open(R+f'raw/{st}{K}.pkl','rb'));L=pickle.load(open(R+f'raw/{st}{Y}.pkl','rb'));key=lambda s:re.sub(r'^0+','',str(s).strip().upper().replace(' ','').replace('-','').replace('/',''))
by={M[f"{Y}|{st}|{x['n']}"]['ac']:x for x in L if f"{Y}|{st}|{x['n']}" in M};T=collections.Counter();low=[]
for x in V:
    ac=M[f"{K}|{st}|{x['n']}"]['ac'];y=by.get(ac);n=len(x['b']);T['booths']+=n
    if not y:T['no Lok Sabha seat']+=n;low.append((ac,None));continue
    tv=np.nansum(np.asarray(x['v'],float),1);tl=np.nansum(np.asarray(y['v'],float),1);I={}
    for j,b in enumerate(y['b']):I.setdefault(key(b[0]),j)
    p=[I.get(key(b[0])) for b in x['b']];ok=[j for j in range(n) if p[j] is not None and tv[j]>50 and tl[p[j]]>50]
    a=np.array([abs(tv[j]-tl[p[j]])/tl[p[j]] for j in ok]) if ok else np.array([1.]);s=float((a<.06).mean())
    if s<.7:T['votes do not agree']+=n;low.append((ac,round(s,2)));continue
    B=[]
    for j,b in enumerate(x['b']):
        q=y['b'][p[j]] if p[j] is not None and (tv[j]<=50 or tl[p[j]]<=50 or abs(tv[j]-tl[p[j]])/tl[p[j]]<.25) else None
        if q:T['same booth']+=1
        B.append((b[0],*q[1:]) if q else tuple(b))
    x['b']=B
pickle.dump(V,open(R+f'raw/{st}{K}.pkl','wb'),4);print(K,st,dict(T),low[:20])

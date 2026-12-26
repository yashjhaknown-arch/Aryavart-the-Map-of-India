# pair the register with the older list again: code, name, place, district, height and year are weighed together
import pickle,sys,re,math,difflib,collections as C
B='./';sys.path[:0]=[B+'rv',B]
import shapely
from geo import layer
import nd6x
PP,G=layer('./site/data/local.json','d');fd=nd6x.maker(PP)
P,O,M0=pickle.load(open(B+'rv/ndm.pkl','rb'))
key=lambda s:re.sub(r'(.)\1',r'\1',re.sub(r'[^a-z]','',re.sub(r'\b(dam|tank|project|reservoir|hep|hpp|mi|m\.i|irrigation|scheme|minor|medium|major|the|no|distt|storage|percolation|barrage|weir|nhpc|sjvnl|ntpc|ujvnl|s\.t|p\.t|lmi|mip)\b','',re.sub(r'\(.*?\)','',s).lower()))).replace('w','v')
KP=[key(p['dm_name']) for p in P];KO=[key(o['n']) for o in O];num=lambda s:re.findall(r'\d+|\b(?:ii|iii|iv|i)\b|upper|lower|left|right|saddle|bhim',s.lower())
dp=[fd(p['s'],p['district']) for p in P];do=[fd(o['s'],o['dt']) for o in O];kx=.92
def rat(a,b,c={}):
    if a==b:return 1.
    k=(a,b)
    if k not in c:c[k]=difflib.SequenceMatcher(None,a,b).ratio()
    return c[k]
def score(i,j):
    p,o=P[i],O[j];s=0;w=[]
    if p['PIC'].strip().upper()==o['c'] and o['c']:s+=2;w.append('code')
    r=rat(KP[i],KO[j]);s+=3*r if r>=.8 else 1.4 if r>=.62 else 0 if r>=.45 else -1
    if num(p['dm_name'])!=num(o['n']) and r>=.62:s-=.6
    d=math.hypot((o['x']-p['x'])*kx,o['y']-p['y'])*111;s+=3 if d<.35 else 2.5 if d<1.2 else 1.5 if d<5 else .5 if d<15 else -.5 if d<50 else -1.5
    if dp[i] is not None and do[j] is not None:s+=1 if dp[i]==do[j] else -.3 if G[dp[i]].distance(G[do[j]])<.02 else -1
    h,k=p['ht_found'] or 0,o['h'] or 0
    if h and k:s+=2 if abs(h-k)<=max(.3,.02*k) else 1 if abs(h-k)<=.1*k else -1 if max(h,k)>1.3*min(h,k) else 0
    y,z=p['cmp_year'] or 0,o['a'] or 0
    if y and z:s+=2 if abs(y-z)<=1 else 1 if abs(y-z)<=5 else -.7
    return s,r,d
if __name__=='__main__':
    bc=C.defaultdict(list);bn=C.defaultdict(list)
    for j,o in enumerate(O):
        if o['c']:bc[o['c']].append(j)
        bn[o['s'],KO[j]].append(j)
    T=shapely.STRtree([shapely.Point(o['x']*kx,o['y']) for o in O]);cand=[]
    for i,p in enumerate(P):
        J=set(bc.get(p['PIC'].strip().upper(),[]))|set(bn.get((p['s'],KP[i]),[]))|{int(j) for j in T.query(shapely.Point(p['x']*kx,p['y']).buffer(.07))}
        if i in M0:J.add(M0[i])
        for j in J:
            if O[j]['s']!=p['s'] and O[j]['c']!=p['PIC'] and M0.get(i)!=j:continue
            s,r,d=score(i,j)
            if s>=4.3 and(r>=.62 or d<.4 or O[j]['c']==p['PIC']) or d<1.2 and s>=3 and(M0.get(i)==j or r>=.8):cand.append((s,i,j,r,d))
    jc={o['c']:j for j,o in enumerate(O)};ic={p['PIC']:i for i,p in enumerate(P)}
    for a,b in(('MH295LH3560','MH09HH0726'),('MH293MH3114','MH09MH1320')):cand.append((99,ic[a],jc[b],1,0))
    cand.sort(reverse=True);M={};U=set();best={}
    for s,i,j,r,d in cand:
        if i in M or j in U:continue
        M[i]=j;U.add(j);best[i]=(s,r,d)
    lost=[i for i in M0 if i not in M];chg=[i for i in M0 if i in M and M[i]!=M0[i]];new=[i for i in M if i not in M0]
    print('before',len(M0),'now',len(M),'lost',len(lost),'changed',len(chg),'new',len(new))
    f=lambda i,j:(P[i]['PIC'],P[i]['dm_name'],P[i]['district'],P[i]['ht_found'],P[i]['cmp_year'],'|',O[j]['c'],O[j]['n'],O[j]['dt'],O[j]['h'],O[j]['a'],'score %.1f name %.2f km %.0f'%score(i,j))
    if len(sys.argv)>1:
        import random;random.seed(4)
        print('LOST');[print(f(i,M0[i])) for i in sorted(lost,key=lambda i:-(P[i]['ht_found'] or 0))[:45]]
        print('CHANGED');[print(f(i,M0[i]),'=>',f(i,M[i])[6:]) for i in sorted(chg,key=lambda i:-(P[i]['ht_found'] or 0))[:30]]
        print('NEW');[print(f(i,M[i])) for i in sorted(new,key=lambda i:-(P[i]['ht_found'] or 0))[:20]]
        print('WEAKEST');[print(f(i,M[i])) for i in sorted(M,key=lambda i:best[i][0])[:30]]
    pickle.dump((P,O,M),open(B+'rv/ndm2.pkl','wb'))

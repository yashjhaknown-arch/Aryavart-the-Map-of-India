# the earlier seat on every seat's page: how many of today's people lived there (by people, no longer by area). From re13/h -> site/data
import pickle,json,sys,os,collections
B='./';sys.path.insert(0,B);sys.argv=['x',B]
import pk
from same12 import same
S='./site/data/';CH=pickle.load(open(B+'out12/x14/ch15.pkl','rb'));PRE=pickle.load(open(B+'out12/x14/ch15x.pkl','rb'))[2];unsure=[];low=[];n=0;no_=0;dif=[]
def quad(v):
    d=collections.defaultdict(dict)
    for i in range(0,len(v),4):d[v[i]][v[i+1]]=v[i+2]
    return d
ls=pk.load(B+'re13/h15/ls.json');fx=0;import numpy as np;_t=json.load(open(B+'re13/data/seats.json'))
sys.argv=['x',B[:-1],B+'re13'];import w10a
SM={g['properties']['i']:(p is not None and p.area*111.2**2*np.cos(np.radians(p.centroid.y))<170) for g,p in zip(_t['objects']['ac']['geometries'],w10a.polys(_t,_t['objects']['ac']['geometries']))}
for f in sorted(os.listdir(S+'old')):
    st=f[:2];o=json.load(open(S+'old/'+f));X=quad(o['x']);Y=quad(o['y']);nm={}
    for g in o['objects']['o']['geometries']:nm[g['properties']['i']]=g['properties']
    R=pk.load(B+f're13/h15/{st}.json');nmO={int(k.split('-')[-1]) if isinstance(k,str) else k:v['n'] for k,v in nm.items()}
    for r in R:
        c=CH.get((st,r[0]))
        if not r[1]:continue
        k,b=c;old=b[2] if k==1 else b[1];s=X.get(r[0],{}).get(old);top=max(X.get(r[0],{0:0}).items(),key=lambda z:z[1])
        if s is None:no_+=1;low.append((f'{st}-{r[0]}',r[1],'none; most from',nmO.get(top[0]),top[1]));r[1][1]=0;continue
        n+=1;dif.append(abs(s-r[1][1]))
        if s<30:low.append((f'{st}-{r[0]}',r[1][0],r[1][1],'people',s,'most from',nmO.get(top[0]),top[1]))
        r[1][1]=s
    # city seats whose known earlier seat lies elsewhere on the rough old map: the page does not say how many came from where
    u=[]
    for r in R:
        c=CH.get((st,r[0]))
        if c and c[0]==2 and X.get(r[0]):
            s=X[r[0]].get(c[1][1],0)
            if s<20 and SM.get(f'{st}-{r[0]}'):u.append(r[0]);unsure.append((f'{st}-{r[0]}',c[1][2],s,'most from',nmO.get(max(X[r[0]].items(),key=lambda z:z[1])[0])))
        for e in r[2]:
            if st=='py':
                for q in e[11]:
                    if q[1]=='CONG':q[1]='INC';fx+=1
    if u:o['u']=u
    else:o.pop('u',None)
    json.dump(o,open(S+'old/'+f,'w'),separators=(',',':'),ensure_ascii=False)
    pk.save(S+st+'.json',R)
    for r in ls.get(st,[]):
        if not r[1]:continue
        c=[(same(v[0],r[1][0]),int(k)) for k,v in o['l'].items()];m=max(c,default=(0,0));s=Y.get(r[0],{}).get(m[1]) if m[0]>=.8 else None;top=max(Y.get(r[0],{0:0}).items(),key=lambda z:z[1])
        if s is None:no_+=1;low.append((f'{st}-ls-{r[0]}',r[1],'none; best name',o['l'].get(str(m[1]),['?'])[0],'most from',o['l'].get(str(top[0]),['?'])[0],top[1]));continue
        n+=1;dif.append(abs(s-r[1][1]))
        if s<30:low.append((f'{st}-ls-{r[0]}',r[1][0],r[1][1],'people',s,'most from',o['l'].get(str(top[0]),['?'])[0],top[1]))
        r[1][1]=s
pk.save(S+'ls.json',ls);print('set',n,'not found',no_,'median change',sorted(dif)[len(dif)//2],'more than 20',sum(d>20 for d in dif));print(len(low))
print('INC',fx,'block hidden:',len(unsure),unsure)
for l in low:print(*l)

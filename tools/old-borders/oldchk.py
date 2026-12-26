# oldchk.py : do the people counted inside every old seat fit its registered voters at the last election on those borders?
import pickle,json,numpy as np,collections,sys
B='./';sys.path.insert(0,B)
from old3 import CODE
AL_=pickle.load(open(B+'out12/ali.pkl','rb'));C=pickle.load(open(B+'out12/con12.pkl','rb'));BY=collections.defaultdict(dict)
for x in C:
    if not x['by']:BY[x['st'],x['y'],x['a']][x['no']]=x
al=[];bad=[]
for st,c in CODE.items():
    Z,A,ids,og=pickle.load(open(B+f'out12/old/{st}_z.pkl','rb'));p=Z.sum(0);
    if st in('ap','ts'):p=p+pickle.load(open(B+f"out12/old/{'ts' if st=='ap' else 'ap'}_z.pkl",'rb'))[0].sum(0)
    e={}
    for (s,y,a),v in sorted(AL_.get(c,{}).items(),key=lambda q:(q[0][1],q[0][2] or 0)):
        for no,j in v[0].items():
            x=BY[s,y,a].get(j)
            if x and x.get('el'):e[no]=x['el']
    q=[(o[1],o[2],p[k],e[o[1]]) for k,o in enumerate(og) if o[1] in e and p[k]>0]
    if not q:print(st,'no voters');continue
    r=np.array([a[2]/a[3] for a in q]);m=np.median(r);z=r/m;al+=list(z);w=[(a[0],a[1],round(a[2]),a[3],round(b,2)) for a,b in zip(q,z) if b<.5 or b>2];bad+=[(st,*x) for x in w]
    print(st,len(q),'people per voter',round(m,2),'within 10/25/50%',[round(100*np.mean(abs(np.log(z))<np.log(1+t))) for t in(.1,.25,.5)],'far off',len(w),w[:7])
al=np.array(al);print('all',len(al),[round(100*float(np.mean(abs(np.log(al))<np.log(1+t))),1) for t in(.1,.25,.5,1)],len(bad))
pickle.dump(bad,open(B+'out12/old/bad.pkl','wb'))

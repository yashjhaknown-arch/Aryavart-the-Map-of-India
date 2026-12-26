# oldname.py : does the town a seat is named after lie inside its old shape?  lists seats whose town lies in another seat's shape
import pickle,sys,re,numpy as np,collections,os
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
from old3 import CODE,names
bad={(b[0],b[1]):b for b in pickle.load(open(B+'out12/old/bad.pkl','rb'))}
import pandas as pd
def one(st):
    b4=names();o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));O=o['O'];h,w=O.shape;og=o['og'];U=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'))['u'];C=pd.read_pickle(B+'out/cen.pkl').kp;C=C[~C.index.duplicated()]
    nm=[re.sub(r'\s*\(.*','',str(x)).strip() for x in U.tv_name.values];pop=U.tv.map(C).fillna(0).values;k3=collections.defaultdict(list)
    for i,x in enumerate(nm):
        n=b4.N(x)
        if n:k3[n[:2]].append(i)
    ys,xs=np.nonzero(O>=0);cnt=np.bincount(O[ys,xs],minlength=len(og));cx=np.bincount(O[ys,xs],xs,minlength=len(og))/np.maximum(cnt,1);cy=np.bincount(O[ys,xs],ys,minlength=len(og))/np.maximum(cnt,1);r=[]
    for k,(c,no,name) in enumerate(og):
        if not cnt[k]:continue
        base=re.sub(r'\b(north|south|east|west|central|rural|urban|city|town|cantonment|cantt|mufassil|sadar|nagar|[ivx]+|[ab])\b\.?','',name,flags=re.I).strip(' -.')
        q=b4.N(base) or b4.N(name)
        if not q:continue
        best=None
        for i in k3.get(q[:2],[]):
            s=b4.sim(q,b4.N(nm[i]))
            if s<.9:continue
            x,y=int((U.x.values[i]-o['x0'])/o['r']),int((o['y1']-U.y.values[i])/o['r'])
            if not(0<=x<w and 0<=y<h):continue
            d=np.hypot(x-cx[k],y-cy[k])*o['r']*111;town=U.tv.values[i]>='800000'
            if d>60:continue
            v=(town*2+np.log10(max(pop[i],50))/2.5+(s-.9)*6-d/25)
            if best is None or v>best[0]:best=(v,i,x,y,s,town,d)
        if best is None:r.append((k,no,name,None));continue
        v,i,x,y,s,town,d=best;l=O[y,x]
        if l==k or l<0:r.append((k,no,name,'in'));continue
        R=3;W=O[max(0,y-R*3):y+R*3+1,max(0,x-R*3):x+R*3+1]
        near=(W==k).any();r.append((k,no,name,'near' if near else 'out',nm[i],int(pop[i]),bool(town),round(d,1),int(l),og[l][1],og[l][2]))
    return st,r,o['r']*111
if __name__=='__main__':
    out={}
    with Pool(4) as p:
        for st,r,res in p.imap_unordered(one,sorted(CODE,key=lambda s:-os.path.getsize(B+f'out12/old/{s}_o.pkl')),chunksize=1):
            out[st]=r;c=collections.Counter(x[3] for x in r);w=[x for x in r if x[3]=='out']
            print('==',st,dict(c),'cell km',round(res,2))
            for x in w:
                f=bad.get((st,x[1]));print('   ',x[1],x[2],'| its town',x[4],x[5],'town' if x[6] else 'village','lies in',x[9],x[10],'km from middle',x[7],'| people/voters',f[5] if f else 'ok')
    pickle.dump(out,open(B+'out12/old/nametest.pkl','wb'))

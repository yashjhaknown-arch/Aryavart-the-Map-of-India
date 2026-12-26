# last selection of the moves: leave out what belongs to Andhra Pradesh's new borders of January 2026 (our map has the borders before) and what the household list contradicts; put places of newer districts back into the right parent
import pickle,pandas as pd,numpy as np,collections
from scipy.spatial import cKDTree
B='./'
R=pd.read_pickle(B+'out12/mvc.pkl');N='ap-sri-potti-sriramulu-nellore'
OUT={('ap-bapatla','ap-prakasam'),(N,'ap-prakasam'),('ap-tirupati',N),('ap-annamayya','ap-ysr-kadapa'),('ap-annamayya','ap-tirupati'),('ap-dr-b-r-ambedkar-konaseema','ap-east-godavari'),('ap-chittoor','ap-annamayya'),('ar-pakke-kessang','ar-east-kameng'),('as-bajali','as-barpeta'),('ml-eastern-west-khasi-hills','ml-west-khasi-hills')}
O3={('as-darrang','as-udalguri')}
x=[(a,b) in OUT or (a,b) in O3 and c=='iii' for a,b,c in zip(R.a,R.b,R.c)];print('left out',sum(x),R[x].groupby(['a','b']).size().to_dict());R=R[~np.array(x)]
exec(open('../tools/villages/dplan3.py').read().split("NEWD={")[0]) if 0 else None
W=pd.read_pickle(B+'out12/w1s.pkl');W['tv']=W.tv.astype(str) if 'tv' in W else W.index.astype(str);W=W.drop_duplicates('tv').set_index('tv');K0=pickle.load(open(B+'out/key.pkl','rb'));S={}
for s,(tv,_) in K0.items():
    for q in tv:S.setdefault(q,s)
W['s']=[S.get(q) for q in W.index];W=W[W.s.notna()];W['D']=W.pc11_d_id.astype(str);par=W[~W.D.isin(['000','nan'])].groupby('s').D.agg(lambda x:x.value_counts().index[0]).to_dict()
src=open('../tools/villages/dplan3.py').read();i=src.index('NEWD={');exec(src[i:src.index('\n',i)]);z=W[W.lg.isin(NEWD)&~W.D.isin(['000','nan'])].copy();z['ok']=[par.get(s)==d for s,d in zip(z.s,z.D)];mv0=dict(zip(R.tv,R.b));add=[]
for (st,l),g in z.groupby(['st','lg']):
    o=g[g.ok];w=g[~g.ok]
    if len(o)<5 or not len(w):continue
    t=cKDTree(np.c_[o.x*.92,o.y]);dd,ii=t.query(np.c_[w.x*.92,w.y])
    for q,s,d,k in zip(w.index,w.s,dd,ii):
        b=o.s.values[k]
        if d*111<6 and b!=s and q not in mv0:add.append((q,s,b,l))
print('back to the parent of a newer district',len(add),collections.Counter((a,b) for _,a,b,_ in add).most_common(12))
M=[(q,a,b) for q,a,b in zip(R.tv,R.a,R.b)]+[(q,a,b) for q,a,b,_ in add];old=pickle.load(open(B+'out12/moves_a.pkl','rb'));pickle.dump(M,open(B+'out12/moves.pkl','wb'))
ch={x for q,a,b in set(old)^set(M) for x in(a,b)};print('moves',len(old),'->',len(M),'districts to build again',len(ch));open(B+'out12/again.txt','w').write(' '.join(sorted(ch)))
print(R[(R.a=='ts-jangaon')|(R.b=='ts-jangaon')].groupby(['a','b','c']).agg(n=('tv','size'),p=('pop','sum')).to_string())

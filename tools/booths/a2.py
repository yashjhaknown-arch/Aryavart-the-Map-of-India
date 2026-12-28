# SAGE table → one file per state and year: segments with candidates, booths and votes
import pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc,sys,pickle,numpy as np,collections,re
sys.path.insert(0,'tools/booths')
Y=int(sys.argv[1]);B='work/'
from sc import SC
COL=['NAME1','NAME2','NAME3','NAME3_b','NAME3_c','election_type','party','candidate','votes','latitude','longitude','geometry_type_b','polygon_id']
gt=collections.Counter()
bad=0;tot=0
for st in sys.argv[2].split(','):
    ns=[k for k,v in SC.items() if v==st];u=pq.read_table(B+f'sage/SAGE_India_{Y}.parquet',columns=COL,filters=[('NAME1','in',ns)]);u=u.filter(pc.starts_with(u['election_type'],'Legislative'))
    if not u.num_rows:continue
    d=u.to_pandas();d['seg']=d.NAME2.fillna('')+('' if st!='dn' else '|')+(d.NAME1 if st=='dn' else '');d['key']=d.NAME3.fillna('')+'|'+d.polygon_id.fillna(-1).astype('int64').astype(str)
    S=[]
    for seg,g in d.groupby('seg',sort=False):
        ck=list(dict.fromkeys(zip(g.candidate.fillna(''),g.party.fillna(''))));ci={c:i for i,c in enumerate(ck)};bk=g.drop_duplicates('key');bi={k:i for i,k in enumerate(bk.key)}
        v=np.zeros((len(bk),len(ck)),float);r=np.array([bi[k] for k in g.key]);c=np.array([ci[x] for x in zip(g.candidate.fillna(''),g.party.fillna(''))]);np.add.at(v,(r,c),g.votes.fillna(0).to_numpy())
        dup=len(g)-len(set(zip(r.tolist(),c.tolist())))
        ok=(v==np.floor(v)).all(1)&(v>=0).all(1)
        bad+=int((~ok).sum());tot+=len(ok)
        b=[(a,x if isinstance(x,str) else None,y if isinstance(y,str) else None,float(la),float(lo),q if isinstance(q,str) else None) for a,x,y,la,lo,q in zip(bk.NAME3,bk.NAME3_b,bk.NAME3_c,bk.latitude,bk.longitude,bk.geometry_type_b)]
        gt.update(x[5] for x in b)
        S.append({'n':seg,'c':ck,'b':[x for x,o in zip(b,ok) if o],'v':v[ok].astype(np.int32),'dup':dup,'bad':int((~ok).sum()),'t':g.election_type.iloc[0]})
    pickle.dump(S,open(B+f'raw/{st}{Y}.pkl','wb'),4)
print(Y,'booths',tot,'unreadable',bad);pickle.dump(gt,open(B+f'raw/_gt{Y}{sys.argv[2][:2]}.pkl','wb'))

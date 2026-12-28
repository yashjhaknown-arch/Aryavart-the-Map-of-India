# the packs as the page reads them, against the source table itself
import json,gzip,sys,numpy as np,pyarrow.parquet as pq,pyarrow.compute as pc,collections
sys.path.insert(0,'tools/booths');from sc import SC
R='./b/';y=sys.argv[1];I=json.load(open(R+f'i{y}.json'));bad=[];nb=nv=0;src=collections.Counter()
for st in sys.argv[2].split(','):
    if st not in I:continue
    d=I[st];b=open(R+f'{st}{y}.bin','rb').read();o=d['d'];V=N=0;P=collections.Counter()
    for e in d['s']:
        z=gzip.decompress(b[o:o+e[6]]);o+=e[6];l=int.from_bytes(z[:4],'little');h=json.loads(z[4:4+l]);a=z[4+l:];v=[];x=s=0
        for c in a:
            x|=(c&127)<<s
            if c>127:s+=7
            else:v.append(x);x=s=0
        if len(v)!=h['n']*len(h['c']) or sum(v)!=e[4] or h['n']!=e[3] or not all(len(h[k])==h['n'] for k in('b','x','y','k')) or 'm' in h and len(h['m'])!=h['n']:bad.append((st,e[:3]))
        V+=sum(v);N+=h['n']
        for j,(n,p) in enumerate(h['c']):P[d['p'][p][1]]+=sum(v[j*h['n']:(j+1)*h['n']])
    assert o==len(b),st
    if d['d']:assert len(gzip.decompress(b[:d['d']]))==6*N,st
    ns=[k for k,s in SC.items() if s==st];t=pq.read_table(f'work/sage/SAGE_India_20{y}.parquet',columns=['NAME1','election_type','party','votes'],filters=[('NAME1','in',ns)]);t=t.filter(pc.starts_with(t['election_type'],'Legislative'));S=pc.sum(t['votes']).as_py()
    q=t.group_by('party').aggregate([('votes','sum')]).to_pydict();q=dict(zip(q['party'],q['votes_sum']));w=max(((abs(P[k or 'Independent']-v)/S,k) for k,v in q.items() if v>.01*S),default=(0,''))
    nb+=N;nv+=V
    if abs(V/S-1)>.002 or w[0]>.002:print(y,st,'votes here/source',round(V/S,4),'largest party gap',round(100*w[0],2),w[1])
print(y,sys.argv[2][:8],'booths',nb,'votes',nv,'faults',bad[:5])

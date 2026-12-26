# every Hindi name in the sources with the spelling it got -> per state: old full spelling -> {Hindi names}
import sys,re,pickle,collections as C,pandas as pd,time,pyarrow.parquet as pq
B='./';sys.argv=['x',B];sys.path[:0]=[B,B+'au'];import ro,v1
T=time.time();R=ro.Ro();R.D=pickle.load(open(B+'out/rod.pkl','rb'));R.dev=v1.rom
D=B+'dl/';m=D+'in-rolls__local_elections/data/master/master_';DV=re.compile('[\u0900-\u097f]')
P=C.defaultdict(lambda:C.defaultdict(set))
tc=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'\s+',' ',str(s).replace('.',' ')).split())
def add(st,x,l=None):
    if isinstance(x,str) and DV.search(x):
        P[st][R(x)].add(x)
        if isinstance(l,str) and l:P[st][tc(l)].add(x);P[st][R(l)].add(x)
for s,st in(('uttar_pradesh','up'),('bihar','br'),('rajasthan','rj'),('jharkhand','jh'),('uttarakhand','uk'),('haryana','hr')):
    c=[x for x in('winner','winner_latin','runner_up','ward_name') if x in pq.ParquetFile(m+s+'.parquet').schema_arrow.names]
    d=pd.read_parquet(m+s+'.parquet',columns=c).drop_duplicates()
    for a,b in set(zip(d.winner,d.winner_latin)):add(st,a,b)
    for k in('runner_up','ward_name'):
        for x in set(d[k].dropna()):add(st,x)
W=pickle.load(open(B+'out/v1a.pkl','rb'))[1]
for L in W.values():
    for x in L:
        if x['w']:add('up',x['w'][0],x['w'][1])
        for y in(x.get('r'),x.get('o')):
            if y:add('up',y[0])
W,_,O=pickle.load(open(B+'out/v2.pkl','rb'))
def rr(r):
    if r:
        add('br',r.get('w'))
        if r.get('r'):add('br',r['r'][0])
for L in W.values():
    for x in L:
        rr(x.get('r21'));rr(x.get('sar'));[rr(z[1]) for z in x['wards']]
        if x.get('o'):add('br',x['o'][0])
for L in O.values():
    for z in L:rr(z[3])
import glob
def tab(st,f,cols):
    n=pq.ParquetFile(f).schema_arrow.names;c=[x for x in cols if x in n]
    for x in pd.read_parquet(f,columns=c).drop_duplicates().itertuples(index=False):
        for y in x:add(st,y)
for f in glob.glob(D+'in-rolls__local_elections_up/data/release/20*/*declared_winner.parquet'):tab('up',f,['candidate_name_raw','ward_name_raw','body_name_raw'])
for f in glob.glob(D+'in-rolls__local_elections_bihar/data/release/urban/patna/*.parquet'):tab('br',f,['candidate_name'])
tab('uk',D+'in-rolls__local_elections_uttarakhand/data/release/ulb_candidates.parquet',['candidate_raw','body_name_raw','winner_summary_raw'])
tab('rj',D+'in-rolls__local_elections_rajasthan/data/release/2026/council_ward_results.parquet',['winner_name','runner_up_name','ward_name','body_name'])
pickle.dump({k:dict(v) for k,v in P.items()},open(B+'au/nm1.pkl','wb'));print({k:len(v) for k,v in P.items()},round(time.time()-T))

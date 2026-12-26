# write the corrected election history (assembly + Lok Sabha) and put the Sopore / Uri outlines right. Always starts from bak12/data
import pickle,json,re,sys,collections
B='.';O=B+'/re13/h15/';sys.path.insert(0,B);sys.argv=['x',B]
import pk,pandas as pd,importlib.util
sp=importlib.util.spec_from_file_location('b4','../tools/seats/b4.py');b4=importlib.util.module_from_spec(sp);sys.modules['b4']=b4;sp.loader.exec_module(b4)
S,seats=pickle.load(open(B+'/out/s3.pkl','rb'));R=pickle.load(open(B+'/out12/x14/link15.pkl','rb'));NM={(x['st'],x['no']):x['name'] for x in seats}
P_=lambda p:{'United Democratic Party':'UDP','nan':'IND','Communist Party of India(Marxist)':'CPM','Tipra Motha Party':'TMP','Voice of the People Party':'VPP','ICS':'IC(S)'}.get(p.strip(),p.strip())
z=pd.read_csv(B+'/dl/sameerumralkar__india-lok-sabha-results/data/ae_candidates.csv.gz',low_memory=False,usecols=['state','year','ac_no','candidate','party','votes']);z=z[(z.state=='Assam')&(z.year==2006)].sort_values('votes',ascending=False)
AS={int(n):([[b4.tc(u.candidate),str(u.party),int(u.votes)] for u in g.head(3).itertuples()],int(g.votes.sum())) for n,g in z.groupby('ac_no')};fx=0
for rows in R['as']:
    for o,k in rows[1]:
        if o['y']==2006 and not o['by'] and o['c'][0][2]!=AS[o['no']][0][0][2]:o['c'],o['vv']=AS[o['no']];fx+=1
print('Assam 2006 put right',fx)
def nm(a):return re.sub(r'\s+',' ',re.sub(r'[€$#*]+','',re.sub(r'\s*\((w|uncontested)\)$','',a,flags=re.I))).strip()
rom=lambda s:re.sub(r'(?<=[\s-])(Ii|Iii|Iv|Vi|Vii|Viii|Ix)\b',lambda m:m[0].upper(),s) if isinstance(s,str) else s
def row(o,k,st,no):
    return [o['y'],o['m'],o['by'],k,rom(o['name']) if b4.N(o['name'])!=b4.N(NM[st,no]) else 0,o['st'].replace('_',' ') if o['st'].replace('_',' ')!=S[st] else 0,o['s'],o['vv'],o['el'],o['to'],o['n'],[[nm(a),P_(p),n] for a,p,n in o['c']]]
AL=pickle.load(open(B+'/out12/ali.pkl','rb'));CON=pickle.load(open(B+'/out12/con12.pkl','rb'));BY=collections.defaultdict(dict);code=__import__('over').code;tr=collections.Counter()
for c in CON:
    if not c['by']:BY[c['st'],c['y'],c['a']][c['no']]=c['name']
def full(c,no,nm):                      # an old seat's name as most elections spell it (the map cuts long names off)
    n=collections.Counter();last={}
    for (st,y,a),v in AL.get(c,{}).items():
        q=BY[st,y,a].get(v[0].get(no))
        if q:n[q]+=1;last[q]=max(last.get(q,0),y)
    if not n:return nm
    q=max(n,key=lambda q:(n[q],last[q]))
    if q!=nm:tr[nm,q]+=1
    return q
P14=pickle.load(open(B+'/out12/x14/pre15.pkl','rb'))[0]['ac'];SH=lambda st,no,b:next((l[0] for l in P14[st,no] if l[2]==b[2] and l[1]==b[1]),b[0])
n0=n1=0;LAST={}
for st,L in R.items():
    old={r[0]:r for r in pk.load(f'{B}/bak12/data/{st}.json')};new=[]
    for no,rows,(k,b) in L:
        new.append([no,[rom(full(code[st],b[2],b[3])),round(100*SH(st,no,b))] if k==1 else 0,[row(o,kk,st,no) for o,kk in rows]]);n0+=len(old[no][2]);n1+=len(rows)
        if new[-1][2][-1][11][0][2]!=old[no][2][-1][11][0][2]:LAST[f'{st}-{no}']=new[-1][2][-1];print('last result differs',st,no,NM[st,no],old[no][2][-1][:7],old[no][2][-1][11][0],'->',new[-1][2][-1][:7],new[-1][2][-1][11][0])
    assert [r[0] for r in new]==list(old),st
    pk.save(O+st+'.json',new)
print('assembly rows',n0,'->',n1,'names spelled out',len(tr),list(tr)[:400:9])

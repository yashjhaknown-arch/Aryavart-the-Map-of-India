# write the corrected election history (assembly + Lok Sabha) and put the Sopore / Uri outlines right. Always starts from bak12/data
import pickle,json,re,sys,collections
B='.';O='./site/data/';sys.path.insert(0,B);sys.argv=['x',B]
import pk,pandas as pd,importlib.util
sp=importlib.util.spec_from_file_location('b4','../tools/seats/b4.py');b4=importlib.util.module_from_spec(sp);sys.modules['b4']=b4;sp.loader.exec_module(b4)
S,seats=pickle.load(open(B+'/out/s3.pkl','rb'));R=pickle.load(open(B+'/out12/link12.pkl','rb'));NM={(x['st'],x['no']):x['name'] for x in seats}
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
n0=n1=0;LAST={}
for st,L in R.items():
    old={r[0]:r for r in pk.load(f'{B}/bak12/data/{st}.json')};new=[]
    for no,rows,(k,b) in L:
        new.append([no,[rom(full(code[st],b[2],b[3])),round(b[0]*100)] if k==1 else 0,[row(o,kk,st,no) for o,kk in rows]]);n0+=len(old[no][2]);n1+=len(rows)
        if new[-1][2][-1][11][0][2]!=old[no][2][-1][11][0][2]:LAST[f'{st}-{no}']=new[-1][2][-1];print('last result differs',st,no,NM[st,no],old[no][2][-1][:7],old[no][2][-1][11][0],'->',new[-1][2][-1][:7],new[-1][2][-1][11][0])
    assert [r[0] for r in new]==list(old),st
    pk.save(O+st+'.json',new)
print('assembly rows',n0,'->',n1,'names spelled out',len(tr),list(tr)[:400:9])
# Lok Sabha
old=pk.load(B+'/bak12/data/ls.json');N=json.load(open(B+'/out12/ls_new.json'));new={}
for st,L in old.items():
    q={r[0]:r for r in N[st]};new[st]=[q[r[0]] for r in L]
    for r in new[st]:
        if r[1]:r[1][0]=rom(r[1][0])
        for e in r[2]:
            e[4]=rom(e[4])
            for c in e[11]:c[0]=nm(c[0])
    for a,b in zip(L,new[st]):assert a[2][-1][11][0][2]==b[2][-1][11][0][2],(st,a[0])
pk.save(O+'ls.json',new);print('Lok Sabha rows',sum(len(r[2]) for L in old.values() for r in L),'->',sum(len(r[2]) for L in new.values() for r in L))
# Sopore (7) and Uri (9): the two outlines carried each other's number. Outline figures stay with the outline, election facts with the number
T=json.load(open(B+'/bak12/data/seats.json'));G=T['objects']['ac']['geometries'];a,b=[next(g for g in G if g['properties']['i']==i) for i in('jk-7','jk-9')];pa,pb=dict(a['properties']),dict(b['properties'])
for g,me,ot in((a,pa,pb),(b,pb,pa)):
    for k in('i','n','t','d','w','y','m'):
        if k in ot:g['properties'][k]=ot[k]
        else:g['properties'].pop(k,None)
for g in G:
    e=LAST.get(g['properties']['i'])
    if e:c=e[11];g['properties'].update(w=c[0][1],y=e[0],m=round(100*(c[0][2]-c[1][2])/e[7],1) if len(c)>1 and e[7] else 100);print(g['properties'])
i,j=G.index(a),G.index(b);G[i],G[j]=G[j],G[i];json.dump(T,open(O+'seats.json','w'),ensure_ascii=False,separators=(',',':'))
for f in('census','since'):
    o=pk.load(f'{B}/bak12/data/{f}.json');x,y=o['i'].index('jk-7'),o['i'].index('jk-9')
    for v in o['v'].values():v[x],v[y]=v[y],v[x]
    pk.save(O+f+'.json',o)
print([(g['properties']['i'],g['properties']['n'],g['properties']['p']) for g in G if g['properties']['i'] in('jk-7','jk-9')])

# Lok Sabha history once more: the earlier seat is the one most of today's people lived in (corrected old borders), unless the seat kept its name; starts from re13/h/ls.json, writes re13/h15/ls.json
import pickle,sys,re,json,collections,numpy as np
B='.';sys.path.insert(0,B);sys.argv=['x',B]
from same12 import same,norm,key
import importlib.util
sp=importlib.util.spec_from_file_location('c4','../tools/seats/c4.py');c4=importlib.util.module_from_spec(sp);sp.loader.exec_module(c4);N=c4.N
S,ls,_=pickle.load(open(B+'/out/p1.pkl','rb'));S=dict(S);S.update(an='Andaman & Nicobar Islands',ch='Chandigarh',dn='Dadra & Nagar Haveli And Daman & Diu',ld='Lakshadweep',la='Ladakh')
CON=pickle.load(open(B+'/out/conp.pkl','rb'));o,PO,b=pickle.load(open(B+'/out12/pre12.pkl','rb'));PRE=o['ls'];R=pickle.load(open(B+'/out/p4.pkl','rb'));raw=json.load(open(B+'/out12/raw_ls.json'))
fixn={('S12',18):'Bhopal',('S12',19):'Hoshangabad'}
sk=lambda s:' '.join(sorted(norm(re.sub('[^a-z]','',w)) for w in re.sub(r'\b(dr|shri|smt|prof|adv)\b','',s.lower().replace('.',' ')).split() if len(re.sub('[^a-z]','',w))>1))
P_=lambda p:{'United Democratic Party':'UDP','nan':'IND','Communist Party of India(Marxist)':'CPM','Tipra Motha Party':'TMP','Voice of the People Party':'VPP','ICS':'IC(S)'}.get(p.strip(),p.strip())
fam={'uk':['Uttarakhand','Uttar_Pradesh'],'jh':['Jharkhand','Bihar'],'cg':['Chhattisgarh','Madhya_Pradesh'],'ts':['Telangana','Andhra_Pradesh'],'la':['Jammu_&_Kashmir'],'ga':['Goa','Goa_Daman_&_Diu']}
F=lambda st:fam.get(st,[S[st].replace(' ','_')])
E3=collections.defaultdict(list)
for c in CON:
    if 1974<=c['y']<=2008 or c['y']<=2021 and c['st'] in('Assam','Jammu_&_Kashmir') and c['dl']!=5:E3[c['st']].append(c)
HAND={}
import pk,os
from numpy import array
def quad(v):
    d=collections.defaultdict(dict)
    for i in range(0,len(v),4):d[v[i]][v[i+1]]=v[i+2]
    return d
LP={}
for f in sorted(os.listdir('./site/data/old')):
    o_=json.load(open('./site/data/old/'+f));Y=quad(o_['y'])
    for no,y in Y.items():LP[f[:2],no]=sorted(((p/100,o_['l'][str(k)][0]) for k,p in y.items() if str(k) in o_['l']),reverse=True)
base=pk.load(B+'/re13/h/ls.json')
old={(st,v[0]):v for st,L in R.items() for v in L};rep=[];out={}
def ev(x,name):
    new={sk(q[0]) for o_,k,ov in old[x['st'],x['no']][1] if k==0 and 2009<=o_['y']<=2019 for q in o_['c'][:3]}
    return len(new&{sk(q[0]) for s in F(x['st']) for c in E3[s] if c['y'] in(1998,1999,2004) and same(c['name'],name) for q in c['c'][:3]})
def row(o_,k,x):
    return [o_['y'],o_['m'],o_['by'],k,o_['name'] if N(o_['name'])!=N(x['name']) else 0,o_['st'].replace('_',' ') if o_['st'].replace('_',' ')!=S[x['st']] else 0,o_['s'],o_['vv'],o_['el'],o_['to'],o_['n'],[[re.sub(r'\s*\((w|uncontested)\)$','',a,flags=re.I),P_(p),n] for a,p,n in o_['c']]]
chg=[];why=[]
for x in ls:
    st,no=x['st'],x['no'];i=f'{st}-{no}';L=LP.get((st,no),[]);r0=next(r for r in base[st] if r[0]==no);xn=re.sub(r'.*\(ex (.*)\)',r'\1',x['name'],flags=re.I) if 'ex ' in x['name'].lower() else x['name'];prev=r0[1][0] if r0[1] else None;k=1
    def keep():out.setdefault(st,[]).append([no,r0[1],r0[2]])
    if not L or st=='as' and 0:keep();continue
    T=L[0];sm=max((p for p in L if p[0]>=.12 and (p[0]>=.25 or p[0]>=.5*T[0] or T[0]<.6) and same(p[1],xn)>=.7),key=lambda p:(same(p[1],xn)>.95,p[0]),default=None);w={p[1]:ev(x,p[1]) for p in L if p[0]>=.12}
    if sm:b=T if T is not sm and (T[0]>=1.5*sm[0] and w[T[1]]>=w[sm[1]]+2 or T[0]>2.5*sm[0] and w[T[1]]>w[sm[1]]) else sm
    else:
        Q=[p for p in L if p[0]>=.25 and (p[0]>=.5*T[0] and w[p[1]]>=w[T[1]]+2 or p[0]>=.8*T[0] and w[p[1]]>=w[T[1]]+1)];b=max(Q,key=lambda p:(w[p[1]],p[0])) if Q else T
        cur=next((p for p in L if prev and same(p[1],prev)>=.9),None)
        if b is T and cur and cur[0]>=.8*T[0] and w[cur[1]]>=w[T[1]]:b=cur           # a near tie stays as it was
        if b[0]<.28 and not(prev and w[b[1]]):b=None
    if b is None or prev and same(b[1],prev)>=.9:keep();continue
    why.append((i,x['name'].title(),prev,'->',b[1],round(b[0]*100),'most',T,'politicians',w))
    rows=[e for e in r0[2] if e[3]==0]
    for s in F(st):
        ys=collections.defaultdict(list)
        for c in E3[s]:ys[c['y'],c['by'],c['m'] if c['by'] else 0].append(c)
        for q in ys.values():
            m=max(q,key=lambda c:same(c['name'],b[1]) if b else 0)
            if b and same(m['name'],b[1])>=.9 and not any(e[0]==m['y'] and e[2]==m['by'] and e[1]==m['m'] for e in rows):rows.append(row(m,k,x))
    for c in CON:                       # before 1974: today's name first, then the earlier seat's name
        if c['y']<1974 and c['st'] in F(st)+c4.SPLIT.get(st,[]):
            t=same(c['name'],xn) or (.8*same(c['name'],b[1]) if b else 0)
            if t>=.7:
                w=[e for e in rows if e[0]==c['y'] and e[2]==c['by']]
                if not w:rows.append(row(c,2,x)+[t])
                elif len(w[0])>12 and w[0][12]<t:rows.remove(w[0]);rows.append(row(c,2,x)+[t])
    rows=sorted([e[:12] for e in rows],key=lambda e:(e[0],e[2],e[1]));new=[no,[b[1],round(b[0]*100)] if b and k==1 else 0,rows];out.setdefault(st,[]).append(new);chg.append(f"{i} {x['name'].title()}: {prev} -> {b and b[1]} ({'area' if k==1 else 'name'}); rows {len(r0[2])}->{len(rows)} [{', '.join(str(e[0]) for e in rows if e[3])}]")
nst=lambda s:re.sub('_',' ',s)
for st,L in out.items():
    for r in L:
        i=f'{st}-ls-{r[0]}';E=r[2]
        bad={'dl-ls-6':'East Delhi','tn-ls-11':'Tiruppur','tn-ls-18':'Tiruppattur','wb-ls-24':'Calcutta North West','ap-ls-22':'Vellore'}.get(i)
        r[2]=[e for e in E if not(bad and e[3]==2 and str(e[4])==bad)]
        if 0:
            for e in r[2]:
                if e[2] and e[0]==2002:e[5]=0
print(len(chg));print('\n'.join(chg));json.dump(out,open(B+'/out12/ls_new15.json','w'),ensure_ascii=False,separators=(',',':'));pk.save(B+'/re13/h15/ls.json',out);print('\n'.join(map(str,why)))

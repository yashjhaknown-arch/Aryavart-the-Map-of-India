# Lok Sabha history again: earlier seat by area (drawn map, names put right), by name where the drawing fails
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
HAND={'ga-1':'Panaji','ga-2':'Mormugao','ts-7':'Secunderabad','ts-9':'Hyderabad','jk-3':'Anantnag','dl-1':'Chandni Chowk'}
old={(st,v[0]):v for st,L in R.items() for v in L};rep=[];out={}
def ev(x,name):
    new={sk(q[0]) for o_,k,ov in old[x['st'],x['no']][1] if k==0 and 2009<=o_['y']<=2019 for q in o_['c'][:3]}
    return len(new&{sk(q[0]) for s in F(x['st']) for c in E3[s] if c['y'] in(1998,1999,2004) and same(c['name'],name) for q in c['c'][:3]})
def row(o_,k,x):
    return [o_['y'],o_['m'],o_['by'],k,o_['name'] if N(o_['name'])!=N(x['name']) else 0,o_['st'].replace('_',' ') if o_['st'].replace('_',' ')!=S[x['st']] else 0,o_['s'],o_['vv'],o_['el'],o_['to'],o_['n'],[[re.sub(r'\s*\((w|uncontested)\)$','',a,flags=re.I),P_(p),n] for a,p,n in o_['c']]]
chg=[]
for x in ls:
    st,no=x['st'],x['no'];i=f'{st}-{no}';L=[(p[0],fixn.get((p[1],p[2]),p[3])) for p in PRE.get((st,no),[])];r0=next(r for r in raw[st] if r[0]==no);xn=re.sub(r'.*\(ex (.*)\)',r'\1',x['name'],flags=re.I) if 'ex ' in x['name'].lower() else x['name']
    if i in HAND:k,b=2,(0,HAND[i])
    else:
        sm=[p for p in L if p[0]>=.15 and same(p[1],xn)];b=max(sm,default=None);T=L[0] if L else None
        if b and T and T is not b and T[0]>2.5*b[0] and ev(x,T[1])>=ev(x,b[1])+2:b=T
        b=b or (T if T and T[0]>=.28 else None);k=1
    prev=r0[1][0] if r0[1] else None
    if st in('an','ch','dn','ld','la') or (b and prev and same(b[1],prev) and k==1) or b is None and not prev:out.setdefault(st,[]).append([no,r0[1],r0[2]]);continue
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
        if i in('jh-ls-2','jh-ls-3','uk-ls-4'):
            for e in r[2]:
                if e[2] and e[0]==2002:e[5]=0
print(len(chg));print('\n'.join(chg));json.dump(out,open(B+'/out12/ls_new.json','w'),ensure_ascii=False,separators=(',',':'))

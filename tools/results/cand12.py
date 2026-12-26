# second opinion: politicians who stood in the last elections on the old borders and the first on the new ones
import sys
sys.argv=['x','.']
exec(open('../tools/results/link12.py').read().split("if __name__=='__main__':")[0])
nk=lambda s:' '.join(w for w in re.sub(r'[^a-z ]',' ',re.sub(r'\b(dr|shri|smt|adv|prof|sri|kumari|mr|mrs|alias.*)\b\.?','',s.lower())).split())
from same12 import norm as _nm
def sk(a):
    w=[x for x in a.split() if len(x)>1];return ' '.join(sorted(_nm(x) for x in w)) if len(w)>1 else ''
X={(x['st'],x['no']):x for x in seats};first=collections.defaultdict(list);last=collections.defaultdict(list)
yn={}
for c in CON:
    s=c['st']
    if not c['by']:yn.setdefault((s,'n' if c['dl']==(5 if s in('Assam','Jammu_&_Kashmir') else 4) else 'o'),set()).add(c['y'])
E2=collections.defaultdict(dict)
code2st={}
for st in S:
    own=S[st].replace(' ','_');cs=code[st]
    for (s,y,a),v in AL[cs].items():
        if v[1]=='order' and s in('Jammu_&_Kashmir','Arunachal_Pradesh','Mizoram','Delhi'):continue
        if y>=(2006 if st in('as','jk') else 1998):
            for no,j in v[0].items():
                w=BY[s,y,a].get(j)
                if w:last[cs,no]+= [sk(nk(q[0])) for q in w['c'][:3]]
res={}
for (st,no),x in X.items():
    raw=RAW[st] if (RAW:=globals().setdefault('RAW',{})) and st in RAW else RAW.setdefault(st,{r[0]:r for r in json.load(open(f'{B}/out12/raw_{st}.json'))})
    f=[e for e in raw[no][2] if e[3]==0][:3 if st not in('as','jk') else 1];C={sk(nk(q[0])) for e in f for q in e[11]}-{''};sc=[];g=x['g'].centroid
    for o,m,a,b in POS[code[st]]:
        d=km((a,b),(g.x,g.y))
        if d<70:
            k=len(C&set(last[code[st],o]))
            if k:sc.append((k,-round(d),o,m))
    res[st,no]=sorted(sc,reverse=True)
pickle.dump(res,open(B+'/out12/cand12.pkl','wb'))
ok=bad=0;L=[]
for k,v in CH.items():
    r=res[k]
    if not r:continue
    o=v[1][2] if v[0]==1 else v[1][1] if v[0]==2 else None;m={q[2]:q[0] for q in r};best=r[0]
    if m.get(o,0)>=best[0]:ok+=1
    elif best[0]>=2 and best[0]>m.get(o,0)+ (0 if o is None else 1) or o is None and best[0]>=1:L.append((k,v[0],o,m.get(o,0),best));bad+=1
print('agree',ok,'other seat has clearly more of the same people',bad,'of',len(res))
print('; '.join(f"{k[0]}-{k[1]} {X[k]['name'].title()} [{ {0:'none',1:'area',2:'name'}[t]}{' '+PRN[f'{k[0]}-{k[1]}'] if t else ''} {m}] -> {b[3]} {b[0]} ({-b[1]} km)" for k,t,o,m,b in sorted(L)))

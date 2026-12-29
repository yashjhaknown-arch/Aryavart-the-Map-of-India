# join report 15 (voters by assembly segment, Lok Sabha 2024) to today's seats -> data/reg24.json {"seat id":[men,women,third gender,of which service voters,total,votes polled on machines]}
import re,sys,json,pickle,collections
from rapidfuzz import fuzz
from scipy.optimize import linear_sum_assignment
import numpy as np
R='./';src=open('code/v33.py').read();exec(re.search(r'NS=\{.*?\}',src,re.S)[0])
low={k.lower().replace('&','and').replace(' ',''):v for k,v in NS.items()};low['andamanandnicobar']='an';low['dadraandnagarhaveli']='dn'
S=json.load(open(R+'data/seats.json'))['objects'];ac=[g['properties'] for g in S['ac']['geometries']];pc=[g['properties'] for g in S['pc']['geometries']]
DIR=[(r'\buttari?\b','north'),(r'\bdakshin\b','south'),(r'\b(purv|purba|purvi)\b','east'),(r'\bpas?ch?im\b','west'),(r'\bmadhya\b','central')]
def en(s):
    s=s.lower()
    for a,b in DIR:s=re.sub(a,b,s)
    return s
norm=lambda s:re.sub(r'(.)\1',r'\1',re.sub(r'[^a-z]','',re.sub(r'\(.*?\)','',en(s))).replace('w','v').replace('ee','i').replace('oo','u').replace('th','t').replace('dh','d'))
T=open('src/eci/15.txt',encoding='utf-8').read().split('\n');st=None;blk=[];cur=None;hold='';tot=[]
num=re.compile(r'^(.*?)\s+((?:\d+\s+){12}\d+)\s*$')
for l in T:
    m=re.match(r'\s*State\s*:\s*(.*\S)',l)
    if m:st=low.get(m[1].lower().replace('&','and').replace(' ',''),st if 0 else None);st or print('?',m[1]);continue
    m=num.match(l)
    if m:
        v=[int(x) for x in m[2].split()];nm=m[1].strip()
        s=np.array([r[1] for r in cur['r']]).sum(0) if cur and cur['r'] else None
        if re.match(r'(PC|State|Grand|Total)\b',nm,re.I) or (s is not None and len(cur['r'])>1 and v[11]==s[11] and v[12]==s[12]):cur and cur.__setitem__('t',v);cur=None;hold='';continue
        if cur is None:tot.append((st,nm,v[11]));continue
        cur['r'].append(((hold+' '+nm).strip(),v));hold='';continue
    m=re.match(r'\s*PC\s*:-?\s*(.*\S)',l)
    if m:
        if cur and cur['r'] and norm(m[1])==norm(cur['n']):continue
        cur={'st':st,'n':m[1].strip(),'r':[]};blk.append(cur);hold='';continue
    if l.strip() and not re.search(r'Election Commission|ASSEMBLY SEGMENT|Electors|General|Other Than|AC NAME|\bTG\b|Valid Votes|Page|NOTA|EVM',l):hold=l.strip()
print('blocks',len(blk),'not summed',[(b['st'],b['n'],len(b['r'])) for b in blk if b.get('t') and sum(r[1][11] for r in b['r'])!=b['t'][11]][:9],'no total',[(b['st'],b['n'],len(b['r'])) for b in blk if not b.get('t')][:9]);print('leftover',tot[:8])
P=collections.defaultdict(list)
for p in pc:P[p['i'].split('-ls-')[0]].append((int(p['i'].split('-')[-1]),p['n']))
A=collections.defaultdict(list)
for a in ac:A[a['i'].rsplit('-',1)[0],a.get('c')].append(a)
out={};weak=[]
for s in P:
    B=[b for b in blk if b['st']==s]
    M=np.array([[fuzz.ratio(norm(b['n']),norm(n)) for _,n in P[s]] for b in B]) if B else None
    if M is None:print('none',s);continue
    for i,j in zip(*linear_sum_assignment(-M)):
        b=B[i];no=P[s][j][0];L=A[s,no]
        if M[i,j]<70:weak.append((s,b['n'],P[s][j],int(M[i,j])))
        if not L or not b['r']:weak.append((s,b['n'],'no segments',len(L),len(b['r'])));continue
        N=np.array([[fuzz.ratio(norm(r[0]),norm(a['n'])) for a in L] for r in b['r']])
        if len(L)!=len(b['r']):weak.append((s,b['n'],'count',len(L),len(b['r'])))
        for x,y in zip(*linear_sum_assignment(-N)):
            r=b['r'][x];a=L[y]
            if N[x,y]<62:weak.append((s,b['n'],r[0],a['n'],a['i'],int(N[x,y])))
            v=r[1];out[a['i']]=[v[0]+v[4]+v[8],v[1]+v[5]+v[9],v[2]+v[6],v[10],v[11],v[12]]
print(len(out),'of',len(ac),'missing',[a['i'] for a in ac if a['i'] not in out][:20]);print(len(weak));[print(w) for w in weak]
bad=[k for k,v in out.items() if v[0]+v[1]+v[2]!=v[4]];print('sum bad',len(bad),bad[:5])
pickle.dump(out,open('reg24.pkl','wb'))

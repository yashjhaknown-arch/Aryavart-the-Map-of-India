# registered voters of every assembly segment in 2024 (men, women, third gender) and votes polled, from the Commission's report 15 -> seg15.pkl; and the last check of the 543
import re,sys,json,pickle,collections
from rapidfuzz import fuzz
sys.path.insert(0,'./tools/shared');import pk
exec(open('code/v33.py').read().split("low={")[0].split("T=open")[0]);src=open('code/v33.py').read();exec(re.search(r'NS=\{.*?\}',src,re.S)[0])
low={k.lower().replace('&','and').replace(' ',''):v for k,v in NS.items()};O=pickle.load(open('v33.pkl','rb'));L=pk.load(R+'data/ls.json')
n=0
for o in O:
    e=[x for x in next(r for r in L[o['st']] if r[0]==o['no'])[2] if x[0]==2024 and not x[2]][-1];nota=sum(x[0] for x in o['r'] if x[3]);n+=(o['va']+nota==e[7])
print('valid votes + NOTA equal the site in',n,'of',len(O))
S=json.load(open(R+'data/seats.json'));P=S['objects'];print(list(P));ac=[g['properties'] for g in P[[k for k in P if 'ac' in k][0]]['geometries']];pc=[g['properties'] for g in P[[k for k in P if 'pc' in k or 'ls' in k][0]]['geometries']];print(len(ac),ac[0],len(pc),pc[0])
norm=lambda s:re.sub(r'[^a-z]','',re.sub(r'\(.*?\)','',s.lower()))
byp=collections.defaultdict(list)
for a in ac:byp[a['i'][:2],a.get('c')].append(a)
pn={}
for p in pc:pn[p['i'].split('-ls-')[0],norm(p['n'])]=int(p['i'].split('-')[-1])
T=open('src/eci/15.txt',encoding='utf-8').read().split('\n');st=None;p=None;rows=[];tots={}
num=re.compile(r'^(.*?)\s+((?:\d+\s+){12}\d+)\s*$')
hold=''
for l in T:
    m=re.match(r'\s*State\s*:\s*(.*\S)',l)
    if m:st=low.get(m[1].lower().replace('&','and').replace(' ',''));st or print('?',m[1]);continue
    m=num.match(l)
    if m:
        v=[int(x) for x in m[2].split()];nm=m[1].strip()
        if nm.startswith('PC:') or nm.lower().startswith('state') or nm.lower().startswith('grand') or nm.lower().startswith('total'):tots[st,p]=v;hold='';continue
        rows.append((st,p,(hold+' '+nm).strip(),v));hold='';continue
    m=re.match(r'\s*PC\s*:-?\s*(.*\S)',l)
    if m:p=m[1].strip();hold='';continue
    if l.strip() and not re.search(r'Election Commission|ASSEMBLY SEGMENT|Electors|General|Other Than|AC NAME|\bTG\b|Valid Votes|Page|NOTA|EVM',l):hold=l.strip()
    elif not l.strip():pass
print('rows',len(rows),'pcs',len(tots),collections.Counter(r[0] for r in rows).most_common(4))
pickle.dump((rows,tots),open('seg15.pkl','wb'))
print([r for r in rows if len(r[2])<3 or 'PC' in r[2]][:5]);print(rows[:2],rows[-2:])

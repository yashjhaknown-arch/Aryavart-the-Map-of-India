# all 543 Lok Sabha seats of 2024: the site's result against the Commission's report 33 (detailed results) -> v33.pkl
import re,sys,json,pickle,collections
sys.path.insert(0,'./tools/shared');import pk
R='./';T=open('src/eci/33.txt',encoding='utf-8').read().split('\n')
NS={'Andhra Pradesh':'ap','Arunachal Pradesh':'ar','Assam':'as','Bihar':'br','Goa':'ga','Gujarat':'gj','Haryana':'hr','Himachal Pradesh':'hp','Karnataka':'ka','Kerala':'kl','Madhya Pradesh':'mp','Maharashtra':'mh','Manipur':'mn','Meghalaya':'ml','Mizoram':'mz','Nagaland':'nl','Odisha':'od','Punjab':'pb','Rajasthan':'rj','Sikkim':'sk','Tamil Nadu':'tn','Tripura':'tr','Uttar Pradesh':'up','West Bengal':'wb','Chhattisgarh':'cg','Jharkhand':'jh','Uttarakhand':'uk','Telangana':'ts','Andaman & Nicobar Islands':'an','Chandigarh':'ch','Dadra & Nagar Haveli and Daman & Diu':'dn','NCT OF Delhi':'dl','Lakshadweep':'ld','Puducherry':'py','Jammu and Kashmir':'jk','Ladakh':'la'}
low={k.lower().replace('&','and').replace(' ',''):v for k,v in NS.items()};st=None;cur=None;O=[]
row=re.compile(r'^\s*(\d+)\s+.*?\s(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$')
for l in T:
    k=l.strip().lower().replace('&','and').replace(' ','')
    if k in low:st=low[k];continue
    m=re.search(r'Constituency:?\s*(\d+)\s*\.\s*(.*?)\s*\(\s*Total Electors\s*(\d+)',l)
    if m:cur={'st':st,'no':int(m[1]),'n':m[2],'el':int(m[3]),'r':[]};O.append(cur);continue
    m=row.match(l)
    if m and cur:
        g=[int(x) for x in m.groups()[:6]];nota='NOTA' in l or 'Nota' in l
        cur['po'],cur['va']=g[1],g[2];cur['r'].append((g[5],g[3],g[4],nota,l[:110]))
print(len(O),collections.Counter(o['st'] for o in O).most_common(5),[o for o in O if not o['r']][:3])
L=pk.load(R+'data/ls.json');bad=[];ok=0;P={}
for o in O:
    rec=next((r for r in L[o['st']] if r[0]==o['no']),None)
    e=[x for x in rec[2] if x[0]==2024 and not x[2]] if rec else None
    if not e:bad.append((o['st'],o['no'],o['n'],'no 2024 result'));continue
    e=e[-1];c=[x[2] for x in e[11]];q=sorted([x[0] for x in o['r'] if not x[3]],reverse=True);P[o['st'],o['no']]=o
    d=[]
    if q[:2]!=c[:2]:d.append(('votes',q[:3],c[:3]))
    if o['el']!=e[8]:d.append(('electors',o['el'],e[8]))
    if o['va']!=e[7]:d.append(('valid',o['va'],e[7]))
    if d:bad.append((o['st'],o['no'],o['n'],d,rec[1]))
    else:ok+=1
print('same',ok,'different',len(bad));K=collections.Counter()
for b in bad:
    if isinstance(b[3],str):print(b);continue
    for x in b[3]:K[x[0]]+=1
print(K);[print(str(b)[:230]) for b in bad if not isinstance(b[3],str) and any(x[0]=='votes' for x in b[3])][:40]
[print(str(b)[:200]) for b in [b for b in bad if not isinstance(b[3],str)][:6]]
pickle.dump(O,open('v33.pkl','wb'))

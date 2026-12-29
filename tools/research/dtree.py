import json,re,csv,collections,openpyxl,os
from rapidfuzz import fuzz
import numpy as np
from scipy.optimize import linear_sum_assignment
exec(open('code/trend3.py').read().split("A,G=")[0]);R='./';E=list(dict.fromkeys(r for r in openpyxl.load_workbook('src/ddb/prolif.xlsx',read_only=True)['Data'].iter_rows(values_only=True) if isinstance(r[2],int)))
CD.update({'Dadara and Nagar Havelli':'dn','Daman and Diu':'dn','NCT of Delhi':'dl'});E=[(a.strip(),b.strip(),y,z,code(s) or print('?',s)) for a,b,y,z,s in E if a and b]
nz=lambda s:re.sub(r'[^a-z]','',re.sub(r'\(.*?\)','',s.lower())).replace('w','v').replace('ee','i').replace('oo','u').replace('th','t').replace('dh','d').replace('bh','b')
L=[g['properties'] for g in list(json.load(open(R+'data/local.json'))['objects'].values())[0]['geometries']];M={};bad=[]
now=collections.defaultdict(set)
for a,b,y,z,s in E:
    if z==2024:now[s].add(b)
AL={'d-la-leh':'Leh (Ladakh)','d-od-subarnapur':'Sonepur'}
for s,N in now.items():
    N=sorted(N);D=[p for p in L if p['i'][2:4]==s]
    if s in('jk','la'):D=[p for p in L if p['i'][2:4] in('jk','la')]
    if not D:print('none',s);continue
    C=np.array([[max(fuzz.ratio(nz(n),nz(p['n'])),fuzz.token_set_ratio(n.lower(),p['n'].lower())*.97,*(fuzz.ratio(nz(n),nz(q)) for q in re.split(r'[()]',p['n']) if len(q)>3)) for p in D] for n in N])
    for i,j in zip(*linear_sum_assignment(-C)):
        if C[i,j]>=45:M[D[j]['i']]=(s,N[i])
        else:bad.append((s,N[i],D[j]['n'],int(C[i,j])))
print(len(M),'of',len(L));print('not matched',bad);print([p['i'] for p in L if p['i'] not in M])
up=collections.defaultdict(set)
for a,b,y,z,s in E:up[s,b,z].add(a)
Y=[1951,1961,1971,1981,1991,2001,2011,2024];T={}
def tree(s,n):
    # steps back in time: [years between, name then, parts it came from]
    st=[];cur={n}
    names={2024:[n]}
    for a,z in reversed(list(zip(Y,Y[1:]))):
        cur=set().union(*(up.get((s,c,z),set()) for c in cur))
        if not cur:break
        names[a]=sorted(cur)
    return names
for i,(s,n) in M.items():
    t=tree(s,n);o=[];last=None
    for y in sorted(t):
        if last and len(last)==1==len(t[y]) and fuzz.ratio(nz(last[0]),nz(t[y][0]))>=78:last=t[y];o[-1][1]=t[y];continue
        if t[y]!=last:o.append([y,t[y]]);last=t[y]
    T[i]=o
cnt={y:{} for y in Y}
for y in Y:
    for a,b,p,z,s in E:
        if p==y:cnt[y].setdefault(s,set()).add(a)
        if z==y:cnt[y].setdefault(s,set()).add(b)
C={y:{s:len(v) for s,v in d.items()} for y,d in cnt.items()};print({y:sum(d.values()) for y,d in C.items()})
print(T['d-hr-bhiwani'],T.get('d-hr-charkhi-dadri'),T.get('d-up-amroha'))
O=json.load(open('dold.json'));json.dump({'t':T,'c':C,'g':O},open(R+'data/dold.json','w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize(R+'data/dold.json'))
with open(R+'api/v1/district-history.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('site_id,district_today,state_code,'.split(',')[:3]+[f'part_of_{y}' for y in Y[:-1]]+['source','confidence']);nm={p['i']:p['n'] for p in L}
    for i,(s,n) in sorted(M.items()):t=tree(s,n);w.writerow([i,nm[i],i[2:4],*['; '.join(t.get(y,[])) for y in Y[:-1]],'India State and District Evolution Database (CC BY 4.0)','research dataset, matched by name'])

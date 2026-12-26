# the 2011 census district (or districts) that each district of the map comes from: number and name of the official table
import csv,pickle,json,re,sys
B='./'
N={}
with open(B+'dl/rel/tv/PC11_TV_DIR.csv',encoding='utf8',errors='replace') as f:
    r=csv.reader(f);next(r)
    for a,b,c,d,n in r:
        if b.isdigit() and b!='000' and c=='00000' and d=='000000':N[int(b)]=re.sub(r'\s*\*+$','',n.strip())
assert len(N)==640,len(N)
O=pickle.load(open(B+'out/d11.pkl','rb'));L=json.load(open(B+'bh/data/local.json'));G=list(L['objects'].values())[0]['geometries']
z=lambda s:re.sub(r'[^a-z]','',s.lower());dif=[]
for g in G:
    p=g['properties'];v=O[p['i'][2:]]
    if len(v)==1 and z(N[v[0]])==z(p['n']):p['cd']=v[0]
    else:p['cd']=[[c,N[c].title() if N[c].isupper() else N[c]] for c in v];dif.append((p['n'],p['cd']))
for g in G:
    p=g['properties'];i=p['i']
    if i=='d-mh-mumbai':p['cd']=[[519,'Mumbai'],[518,'Mumbai Suburban']]
    if i=='d-tn-chennai':p['cd']=[[603,'Chennai']]+p['cd']
    if i[2:4]=='dl':p['cd']=0          # Delhi was one place in the village file; its districts were redrawn in 2012 and 2025
    if not isinstance(p['cd'],int):p['cd']=[[a,re.sub(r'\s+',' ',b).replace(' Of ',' of ').replace(' And ',' and ')] for a,b in p['cd']]
print(len(dif),dif[:200] if len(sys.argv)>1 else '')
json.dump(L,open(B+'bh/data/local.json','w'),ensure_ascii=False,separators=(',',':'))

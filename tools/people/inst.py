import re,csv,json,sys,time,subprocess,collections
B='work/more/'
sys.argv=['x'];exec(open('tools/nature/lists.py').read().split('# tiger reserves')[0])
from rapidfuzz import fuzz
B='work/more/'
B+='wd/';t=wt('iitw');B=B[:-3];I=[]
for m in re.finditer(r'\{\|',t):
    b=t[m.start():t.find('\n|}',m.start())];R=[[clean(x).strip('| ') for x in r] for r in rows(b)];R=[[x for x in r if x] for r in R]
    for r in R:
        if len(r)>=6 and r[4] in('IIT','IIM','IIIT','IISER','AIIMS','NIT') and r[0]!='Institute':I.append(r[:5])
P=[]
for f in('inst','inst2'):
    for r in csv.DictReader(open(B+'wd/'+f+'.csv')):
        q=re.match(r'Point\(([\d.]+) ([\d.]+)\)',r['c'])
        if q:P.append((r['iLabel'],float(q[1]),float(q[2])))
k=lambda s:re.sub(r'[^a-z]','',s.lower().replace('kolkata','calcutta').replace('banaras hindu university','bhu').replace('thiruvananthapuram','trivandrum'))
O=[];miss=[]
for r in I:
    ty=r[4];full={'IIT':'Indian Institute of Technology','IIM':'Indian Institute of Management','IIIT':'Information Technology','IISER':'Science Education','AIIMS':'All India Institute','NIT':'National Institute of Technology'}[ty]
    c=[(max(fuzz.ratio(k(r[0]),k(p[0])),fuzz.ratio(k(ty+r[1]),k(p[0]))),p) for p in P if full in p[0] or p[0].startswith(ty)]
    c=[x for x in c if k(r[1]) in k(x[1][0]) or x[0]>=93];c.sort(reverse=True,key=lambda x:x[0])
    if c:O.append([ty,r[0],r[1],r[2],r[3],round(c[0][1][1],4),round(c[0][1][2],4)])
    else:miss.append(r)
print(len(I),collections.Counter(r[4] for r in I),len(O),'missing',len(miss))
cf=B+'wd/osm.json'
try:C=json.load(open(cf))
except:C={}
import urllib.request,urllib.parse
for r in miss:
    q=f'{r[0]}, India'
    for q in(f'{r[4]} {r[1]}, India',f'{r[0]}, India'):
        if q in C and not C[q]:continue
        if q not in C:
            u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'format':'json','limit':3,'countrycodes':'in'})
            try:C[q]=[(x['display_name'],float(x['lon']),float(x['lat']),x.get('type')) for x in json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'atlas-data-check/1.0'}),timeout=20).read())]
            except Exception as e:print('!',q,e);C[q]=[]
            time.sleep(1.5)
        if C[q]:
            O.append([r[4],r[0],r[1],r[2],r[3],round(C[q][0][1],4),round(C[q][0][2],4)]);print('osm',r[0],'->',C[q][0][0][:80],C[q][0][3]);break
    else:print('none',r)
json.dump(C,open(cf,'w'));json.dump(O,open(B+'inst.json','w'),ensure_ascii=False);print(len(O))

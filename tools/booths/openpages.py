# open the pages found on district sites and list the files behind them: open.py HOSTREGEX [ds file]
import sys,json,re,html,urllib.request,urllib.parse,gzip,time;sys.path.insert(0,'work/n75/code')
from hits import hits
D='work/n75/';rx=re.compile(sys.argv[1]);o=[]
def get(u):
    u=urllib.parse.quote(u,safe=':/?=&%#+,;@()!~*\'');r=urllib.request.Request(u,headers={'User-Agent':'atlas-data-check/1.0','Accept-Encoding':'gzip'})
    with urllib.request.urlopen(r,timeout=30) as f:b=f.read(3_000_000);return (gzip.decompress(b) if f.headers.get('Content-Encoding')=='gzip' else b).decode('utf-8','replace')
seen=set()
for l in open(D+(sys.argv[2] if len(sys.argv)>2 else 'ds_f20.jsonl')):
    r=json.loads(l)
    if not r['host'] or not rx.search(r['host']) or r['host'] in seen:continue
    seen.add(r['host'])
    for t,u in dict.fromkeys(map(tuple,hits(r))):
        u=urllib.parse.urljoin('https://'+r['host']+'/',u)
        if re.search(r'(?i)\.pdf',u):o.append((r['host'],t,u,t));continue
        try:s=get(u)
        except Exception as e:print('ERR',t[:50],str(e)[:60]);continue
        L=[(html.unescape(a),re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',b))).strip()) for a,b in re.findall(r'<a [^>]*?href=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>',s)]
        k=[x for x in dict.fromkeys(L) if re.search(r'(?i)\.(pdf|xlsx?|zip)(\?|$)|uploads/20|drive\.google',x[0])];d=re.search(r'(?:Publish Date|Date|दिनांक|प्रकाशन)[^0-9]{0,40}(\d\d/\d\d/20\d\d|20\d\d)',re.sub(r'<[^>]+>',' ',s))
        for a,b in k:o.append((r['host'],t,a,b))
        time.sleep(.8)
json.dump(o,open(D+'open_'+re.sub(r'\W+','_',sys.argv[1])+'.json','w'),ensure_ascii=False,indent=0);import collections
print(len(o),'files',collections.Counter(x[0] for x in o))
for x in o[:int(sys.argv[3]) if len(sys.argv)>3 else 60]:print(x[0].split('.')[0],'|',x[1][:60],'|',x[3][:40],'|',x[2][-90:])

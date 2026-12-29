# every file behind the Form 20 pages found so far, for one state's hosts → files_<st>.json: collect.py ST hostregex titleregex [notregex]
import sys,json,re,html,urllib.request,urllib.parse,gzip,time,glob,concurrent.futures as cf
sys.path.insert(0,'work/n75/code')
D='work/n75/';st,hr,tr=sys.argv[1],re.compile(sys.argv[2]),re.compile(sys.argv[3]);nr=re.compile(sys.argv[4]) if len(sys.argv)>4 else None
def get(u):
    r=urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%#+,;@()!~*\''),headers={'User-Agent':'atlas-data-check/1.0','Accept-Encoding':'gzip'})
    with urllib.request.urlopen(r,timeout=30) as f:b=f.read(3_000_000);return (gzip.decompress(b) if f.headers.get('Content-Encoding')=='gzip' else b).decode('utf-8','replace')
P={};F={}
for f in glob.glob(D+'ds_*.jsonl')+glob.glob(D+'el*.jsonl'):
    for l in open(f):
        r=json.loads(l);h=r.get('host')
        if not h or not hr.search(h):continue
        for t,u in (r.get('items') or [])+(r.get('f') or []):
            u=urllib.parse.urljoin(f'https://{h}/',u)
            if not tr.search(t) or nr and nr.search(t) or re.search(r'facebook|twitter|whatsapp|\?s=',u):continue
            if re.search(r'(?i)\.pdf|uploads/',u):F.setdefault(u,(h,t,''))
            else:P.setdefault(u,(h,t))
H={}
def open1(x):
    u,(h,t)=x
    try:s=get(u)
    except Exception as e:return u,h,t,None,str(e)[:60]
    s=re.sub(r'<(script|style)[\s\S]*?</\1>','',s);o=[]
    for row in re.findall(r'<tr[\s\S]*?</tr>|<li[\s\S]*?</li>|<a [\s\S]*?</a>',s):
        for a in re.findall(r'href=["\']([^"\']+\.(?:pdf|PDF|xlsx?|zip)[^"\']*)["\']',row):o.append((urllib.parse.urljoin(u,html.unescape(a)),re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',row))).strip()[:160]))
    time.sleep(.6);return u,h,t,o,''
with cf.ThreadPoolExecutor(5) as ex:
    for u,h,t,o,e in ex.map(open1,P.items()):
        if o is None:print('ERR',h,t[:60],e);continue
        for a,b in o:F.setdefault(a,(h,t,b))
C={}
for a,(h,t,b) in F.items():C.setdefault(a,[]).append(h)
json.dump([(a,)+x for a,x in F.items()],open(D+f'files_{st}.json','w'),ensure_ascii=False,indent=0);import collections
print(st,'pages',len(P),'files',len(F),collections.Counter(x[0] for x in F.values()))

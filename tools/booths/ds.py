# district websites: what does their own search find for a query → ds_<tag>.jsonl {st,d,host,q,items:[[title,url]]}.  ds.py TAG "query" [states,comma]
import sys,json,re,html,threading,queue,time,urllib.request,urllib.parse,gzip,os,ssl
D='work/n75/';tag,q=sys.argv[1],sys.argv[2];only=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
OUT=D+f'ds_{tag}.jsonl';done=set()
if os.path.exists(OUT):done={json.loads(l)['d'] for l in open(OUT)}
wd=json.load(open(D+'wd.json'))['results']['bindings'];H={}
for n,st,h in [('Palghar district','Konkan division','palghar.gov.in'),('Chhatrapati Sambhajinagar district','Sambhajinagar division','aurangabad.gov.in')]:H[n]=(st,[h])
for x in wd:
    n=x['dLabel']['value'];h=urllib.parse.urlsplit(x['w']['value']).netloc.lower().removeprefix('www.');H.setdefault(n,(x.get('sLabel',{}).get('value') or '',[]))[1].append(h)
OK=json.load(open(D+'okhost.json')) if os.path.exists(D+'okhost.json') else {}
def variants(n,hs):
    v=[OK[n]] if OK.get(n) else []
    for h in hs:
        v+=[h];a=h.split('.')[0];v+=[a+'.nic.in',a+'.gov.in']
        p=h.split('.')
        if len(p)>=4 and p[-2:]==['nic','in']:v+=[p[0]+'.'+p[1]+'.gov.in']
    return list(dict.fromkeys(v))
def get(u,t=22):
    r=urllib.request.Request(u,headers={'User-Agent':'atlas-data-check/1.0','Accept-Encoding':'gzip'})
    with urllib.request.urlopen(r,timeout=t) as f:
        b=f.read(3_000_000);b=gzip.decompress(b) if f.headers.get('Content-Encoding')=='gzip' else b;return f.geturl(),b.decode('utf-8','replace')
def links(s):return [(re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))).strip(),html.unescape(u)) for u,t in re.findall(r'<a [^>]*?href=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>',s)]
WANT=lambda L:sum(bool(re.search(r'(?i)form[\s_–-]*(no\.?)?[\s_–-]*(20|xx)\b|f-?20\b|(नमुना|प्रारूप|प्रारुप|फॉर्म|फार्म|प्रपत्र|படிவம்|ఫారం|ಫಾರ್ಮ್|ফর্ম|ફોર્મ)[\s-]*(20|२०)|final result sheet|booth[\s-]*wise|polling station[\s-]*wise',t+' '+urllib.parse.unquote(u))) for t,u in L)
PG=int(os.environ.get('PG','1'));Q=queue.Queue();L=threading.Lock();F=open(OUT,'a');N=[0,0]
def work():
    while True:
        try:n,(st,hs)=Q.get_nowait()
        except queue.Empty:return
        rec=None;err=[]
        for h in ([OK[n]] if OK.get(n) else variants(n,hs)[:4] if not os.environ.get('KNOWN') else []):
            try:
                it=[];pg=1;u,s=get(f'https://{h}/'+os.environ.get('LP','')+'?s='+urllib.parse.quote_plus(q))
                if len(s)<3000:err.append((h,'short'));continue
                h2=urllib.parse.urlsplit(u).netloc
                while True:
                    X=links(s);m=re.search(r'(?i)<(?:main|div)[^>]+(?:id|class)="[^"]*(?:maincontent|search-res|main-content|row-content)[^"]*"',s);b=s[m.start():] if m else s
                    new=[x for x in links(b) if x not in it and re.search(r'/(document|notice|page|download|wp-content|uploads|form|election|[a-z0-9-]*20)',x[1].lower())];it+=new
                    nx=[x[1] for x in X if re.search(r'/page/%d/'%(pg+1),x[1])]
                    if not nx or pg>=(30 if WANT(new) else PG):break
                    pg+=1;time.sleep(1);_,s=get(urllib.parse.urljoin(u,nx[0]))
                rec={'d':n,'st':st,'host':h2,'q':q,'pages':pg,'items':it};break
            except Exception as e:err.append((h,str(e)[:60]));time.sleep(.5)
        with L:
            N[0]+=1
            if rec:N[1]+=1;OK[n]=rec['host']
            F.write(json.dumps(rec or {'d':n,'st':st,'host':None,'err':err},ensure_ascii=False)+'\n');F.flush()
            if N[0]%25==0:json.dump(OK,open(D+'okhost.json','w'));print(N,flush=True)
        time.sleep(.6)
for n,v in H.items():
    if n not in done and (not only or any(o in v[0] for o in only)):Q.put((n,v))
print('todo',Q.qsize(),flush=True);T=[threading.Thread(target=work) for _ in range(6)];[t.start() for t in T];[t.join() for t in T];json.dump(OK,open(D+'okhost.json','w'));print('fin',N)

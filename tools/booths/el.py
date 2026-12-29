# the election pages in the menus of district websites → files that look like booth results: el.py OUT  (hosts from okhost.json, those done are skipped)
import sys,json,re,html,threading,queue,time,urllib.request,urllib.parse,gzip,os
sys.path.insert(0,'work/n75/code')
D='work/n75/';OUT=D+sys.argv[1];OK=json.load(open(D+'okhost.json'));done={json.loads(l)['host'] for l in open(OUT)} if os.path.exists(OUT) else set()
SKIP=set('Lucknow division,Ayodhya division,Meerut division,Kanpur division,Moradabad division,Prayagraj division,Agra division,Aligarh division,Bareilly division,Mirzapur division,Devipatan division,Chitrakoot division,Varanasi division,Azamgarh division,Saharanpur division,Basti division,Jhansi division,Gorakhpur division,Patna division,Munger division,Tirhut division,Magadh division,Purnia division,Darbhanga division,Saran division,Kosi division,Bhagalpur division,Kerala,Delhi division'.split(','))
ST={}
for x in json.load(open(D+'wd.json'))['results']['bindings']:ST.setdefault(x['dLabel']['value'],x.get('sLabel',{}).get('value') or '')
EL=re.compile(r'(?i)elect|निर्वाचन|चुनाव|निवडणूक|निवडणुक|ਚੋਣ|ચૂંટણી|ಚುನಾವಣ|ఎన్నిక|தேர்தல்|ନିର୍ବାଚନ|নিৰ্বাচন|নির্বাচন|result|निकाल|परिणाम|vidhan|assembly|lok ?sabha|विधान ?सभा|लोक ?सभा|form.?20')
F2=re.compile(r'(?i)form[\s_–.%-]*(no\.?)?[\s_–%-]*(2\s?0|xx)(?!\d)|(नमुना|प्रारूप|प्रारुप|फॉर्म|फार्म|प्रपत्र)[\s–-]*(20|२०)(?!\d)|(booth|polling station|ps|ac|constituency)[\s_-]*wise|result[\s_-]*sheet|final[\s_-]*result|round[\s_-]*wise|मतदान केन्?द्र ?वार|बूथ ?वार|मतदान केंद्र ?निहाय')
NO=re.compile(r'(?i)facebook|twitter|whatsapp|electric|voter-?list|electoral-?roll|eroll|\.(jpg|png|jpeg|gif)|instagram|youtube|google|eci\.gov|nvsp|mailto|tel:|#|javascript')
def get(u,t=22):
    r=urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%#+,;@()!~*\''),headers={'User-Agent':'atlas-data-check/1.0','Accept-Encoding':'gzip'})
    with urllib.request.urlopen(r,timeout=t) as f:
        if 'html' not in (f.headers.get('Content-Type') or ''):return ''
        b=f.read(3_000_000);return (gzip.decompress(b) if f.headers.get('Content-Encoding')=='gzip' else b).decode('utf-8','replace')
def links(s,base):return [(re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))).strip()[:140],urllib.parse.urljoin(base,html.unescape(u).strip())) for u,t in re.findall(r'<a [^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>',s)]
Q=queue.Queue();L=threading.Lock();F=open(OUT,'a');N=[0,0,0]
def work():
    while True:
        try:n,h=Q.get_nowait()
        except queue.Empty:return
        rec={'d':n,'st':ST.get(n),'host':h,'pages':0,'f':[],'e':[]}
        try:
            b=f'https://{h}/';H=links(get(b),b);T=[(t,u) for t,u in dict.fromkeys(H) if EL.search(t+' '+urllib.parse.unquote(u)) and not NO.search(u) and urllib.parse.urlsplit(u).netloc.endswith(h.split('.',1)[-1])]
            seen={b};q=[x for x in T if not re.search(r'(?i)\.pdf',x[1])][:9];fl=[x for x in H if F2.search(x[0]+' '+urllib.parse.unquote(x[1]))]
            for t,u in q:
                if u in seen or rec['pages']>=9:continue
                seen.add(u);rec['pages']+=1;time.sleep(.7)
                try:X=links(get(u),u)
                except Exception as e:rec['e'].append(str(e)[:40]);continue
                new=[x for x in X if x not in H]
                rec.setdefault('p',[]).append((t[:60],u,len(new),[x[0][:70] for x in new if EL.search(x[0])][:12]))
                fl+=[x for x in new if F2.search(x[0]+' '+urllib.parse.unquote(x[1].split('/')[-1]))]
                for x in new:# one level further, only into pages that name the sheets
                    if F2.search(x[0]) and not re.search(r'(?i)\.pdf|uploads/',x[1]) and x[1] not in seen and rec['pages']<14 and urllib.parse.urlsplit(x[1]).netloc==h:
                        seen.add(x[1]);rec['pages']+=1;time.sleep(.7)
                        try:fl+=[(x[0][:70]+' > '+y[0],y[1]) for y in links(get(x[1]),x[1]) if y not in H and re.search(r'(?i)\.pdf|\.xls|uploads/20|\.zip',y[1])]
                        except Exception as e:rec['e'].append(str(e)[:40])
            rec['f']=list(dict.fromkeys(map(tuple,fl)))
        except Exception as e:rec['e'].append('home '+str(e)[:60])
        with L:
            N[0]+=1;N[1]+=bool(rec['f']);N[2]+=rec['pages'];F.write(json.dumps(rec,ensure_ascii=False)+'\n');F.flush()
            if N[0]%20==0:print(N,flush=True)
only=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None
for n,h in OK.items():
    if h not in done and (ST.get(n) in only if only else ST.get(n) not in SKIP):Q.put((n,h))
print('todo',Q.qsize(),flush=True);T=[threading.Thread(target=work) for _ in range(6)];[t.start() for t in T];[t.join() for t in T];print('fin',N)

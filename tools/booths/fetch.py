# fetch the files of files_<st>.json whose title fits, one after the other, into n75/dl/<st>/ : fetch.py ST titleregex [notregex]
import sys,json,re,os,time,hashlib,urllib.request,urllib.parse,threading,queue
D='work/n75/';st=sys.argv[1];tr=re.compile(sys.argv[2]);nr=re.compile(sys.argv[3]) if len(sys.argv)>3 else None
o=D+f'dl/{st}/';os.makedirs(o,exist_ok=True);I=json.load(open(o+'i.json')) if os.path.exists(o+'i.json') else {}
W=[x for x in json.load(open(D+f'files_{st}.json')) if tr.search(x[1]+' '+x[2]+' '+x[3]) and not (nr and nr.search(x[1]+' '+x[2]+' '+x[3])) and x[0] not in I]
Q=queue.Queue();[Q.put(x) for x in W];L=threading.Lock();t0=time.time();print('todo',len(W),flush=True)
def work():
    while time.time()-t0<float(os.environ.get('MAXT','1500')):
        try:u,h,t,b=Q.get_nowait()
        except queue.Empty:return
        try:
            r=urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%#+,;@()!~*\''),headers={'User-Agent':'atlas-data-check/1.0'})
            with urllib.request.urlopen(r,timeout=60) as f:d=f.read(80_000_000)
            n=hashlib.md5(u.encode()).hexdigest()[:10]+('.pdf' if d[:5]==b'%PDF-' else '.bin');open(o+n,'wb').write(d)
            with L:I[u]=[n,len(d),h,t,b];json.dump(I,open(o+'i.json','w'),ensure_ascii=False,indent=0)
        except Exception as e:print('ERR',u[-60:],str(e)[:70],flush=True)
        time.sleep(.6)
T=[threading.Thread(target=work) for _ in range(3)];[t.start() for t in T];[t.join() for t in T];print('have',len(I),'MB',round(sum(v[1] for v in I.values())/1e6),'left',Q.qsize())

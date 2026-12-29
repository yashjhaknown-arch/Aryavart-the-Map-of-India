# fetch a list of files from one office, one after the other: bulk.py OUTDIR LIST.json [seconds between]   LIST = [[url,name],...]
import sys,json,os,time,threading,queue;sys.path.insert(0,'work/n75/code')
from ls import get
o=sys.argv[1].rstrip('/')+'/';os.makedirs(o,exist_ok=True);W=[x for x in json.load(open(sys.argv[2])) if not os.path.exists(o+x[1])];gap=float(sys.argv[3]) if len(sys.argv)>3 else .7;Q=queue.Queue();[Q.put((u,n,0)) for u,n in W];N=[0,0,0];t0=time.time();print('todo',len(W),flush=True)
def work():
    while True:
        try:u,n,k=Q.get_nowait()
        except queue.Empty:return
        try:
            d=get(u,True,90)
            if d[:5]!=b'%PDF-' and b'%PDF-' not in d[:1024]:raise Exception('no pdf '+repr(d[:30]))
            open(o+n,'wb').write(d);N[0]+=1;N[1]+=len(d)
            if N[0]%20==0:print(N[0],round(N[1]/1e6),'MB',round(time.time()-t0),'s',flush=True)
        except Exception as e:
            if k<2 and 'no pdf' not in str(e) and '404' not in str(e):Q.put((u,n,k+1));time.sleep(3)
            else:N[2]+=1;print('ERR',n,str(e)[:80],flush=True)
        time.sleep(gap)
T=[threading.Thread(target=work) for _ in range(2)];[t.start() for t in T];[t.join() for t in T];print('fin',N[0],round(N[1]/1e6),'MB failed',N[2],round(time.time()-t0),'s')

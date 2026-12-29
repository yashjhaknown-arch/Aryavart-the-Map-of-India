# files of one office with numbers in their address: get.py FOLDER 'https://…/{:03d}.pdf' from to
import sys,requests,time,os,collections
fo,u,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);S=requests.Session();S.headers['User-Agent']='atlas-data-check/1.0';c=collections.Counter();D='work/b14/f/'+fo+'/';os.makedirs(D,exist_ok=True)
for n in range(a,b+1):
    p=D+f'{n}.pdf'
    if os.path.exists(p):c['have']+=1;continue
    for t in range(4):
        try:
            r=S.get(u.format(n),timeout=60);ok=r.status_code==200 and b'%PDF' in r.content[:1024]
            if ok:open(p,'wb').write(r.content)
            c['ok' if ok else r.status_code]+=1;break
        except Exception as e:time.sleep(3*(t+1))
    else:c['failed']+=1
    time.sleep(.7)
print(fo,dict(c))

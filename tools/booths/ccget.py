# fetch files out of the public web archive: ccget.py FOLDER 'regex on the address' [number pattern]
import sys,re,urllib.parse,pickle,gzip,os,io,requests,concurrent.futures as cf,time
C=pickle.load(open('work/b14/ccfiles.pkl','rb'));D='work/b14/f/'
fo,rx=sys.argv[1],re.compile(sys.argv[2],re.I);num=re.compile(sys.argv[3]) if len(sys.argv)>3 else re.compile(r'(\d+)\D*$')
L=[k for k in C if rx.search(k) and C[k]['best'][0]<int(os.environ.get('MAX','99000000'))];os.makedirs(D+fo,exist_ok=True);J=[]
for k in L:
    m=num.search(k);n=m.group(1).lstrip('0') or '0' if m else re.sub(r'\W+','_',k)[-40:]
    J.append((n,k))
dl=[float(os.environ.get('P','3'))];LOW=dl[0];ROW=[0]
def go(j):
    n,k=j;b=C[k]['best'];p=D+fo+'/'+n+'.pdf'
    if os.path.exists(p):return 'have'
    er=''
    for i in range(14):
        time.sleep(dl[0])
        try:
            r=S.get('https://data.commoncrawl.org/'+b[2],headers={'Range':f'bytes={b[3]}-{b[3]+b[0]-1}'},timeout=90)
            if r.status_code==206:
                CN[206]+=1;ROW[0]=0
                dl[0]=max(LOW,dl[0]*.95)
                x=gzip.decompress(r.content)
                if x[:5]==b'WARC/':h=x.index(b'\r\n\r\n')+4
                else:h=x.index(b'\n')+1  # the older form: one line, then the answer of the server
                h2=x.find(b'\r\n\r\n',h);h2,w=(h2,4) if h2>=0 else (x.index(b'\n\n',h),2);hd=x[h:h2].decode('latin1');body=x[h2+w:]
                if re.search(r'transfer-encoding:\s*chunked',hd,re.I) and re.match(rb'^[0-9a-fA-F]+\r\n',body[:12]):
                    o=b'';q=body
                    while q:
                        e=q.find(b'\r\n')
                        if e<0:break  # the copy in the archive is cut off here
                        z=int(q[:e].split(b';')[0],16)
                        if not z:break
                        o+=q[e+2:e+2+z];q=q[e+4+z:]
                    body=o
                if re.search(r'content-encoding:\s*gzip',hd,re.I) and body[:2]==b'\x1f\x8b':body=gzip.decompress(body)
                open(p,'wb').write(body);return 'ok' if body[:1024].find(b'%PDF')>=0 else 'not pdf'
            CN[r.status_code]+=1
            if r.status_code in(403,503,429):
                ROW[0]+=1;dl[0]=min(12,dl[0]*1.3);time.sleep(min(600,20*ROW[0]));continue
            return str(r.status_code)
        except Exception as e:time.sleep(3);er=repr(e)[:60]
    return 'failed '+er
S=requests.Session()
import collections
CN=collections.Counter()
import collections
t=time.time()
with cf.ThreadPoolExecutor(int(os.environ.get('W','1'))) as ex:print(fo,len(J),flush=True) if 0 else print(fo,len(J),collections.Counter(ex.map(go,J)),round(time.time()-t),'s',dict(CN),flush=True)

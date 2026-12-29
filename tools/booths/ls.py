# list links of a page: ls.py URL [regex] ; uses ca/<host>.pem when it exists
import sys,re,html,ssl,os,urllib.request,urllib.parse,gzip
C='work/n75/ca/'
def get(u,raw=False,t=45):
    h=urllib.parse.urlsplit(u).netloc;f=C+h+'.pem';f=f if os.path.exists(f) else C+h.replace('www.','')+'.pem';c=ssl.create_default_context(cafile=f) if os.path.exists(f) else None
    r=urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%#+,;@()!~*\'$'),headers={'User-Agent':'atlas-data-check/1.0','Accept-Encoding':'gzip'})
    with urllib.request.urlopen(r,timeout=t,context=c) as q:
        b=q.read(80_000_000);b=gzip.decompress(b) if q.headers.get('Content-Encoding')=='gzip' else b;return b if raw else (b.decode('utf-8','replace'),q.geturl())
def links(s,b):return [(re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))).strip(),urllib.parse.urljoin(b,html.unescape(u.replace('\\','/')).strip())) for u,t in re.findall(r'<a [^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>',s,re.I)]
if __name__=='__main__':
    s,b=get(sys.argv[1]);x=re.compile(sys.argv[2] if len(sys.argv)>2 else '.',re.I);k=[l for l in dict.fromkeys(links(s,b)) if x.search(l[0]+' '+l[1])];print(b,len(s),'links',len(k))
    for t,u in k[:int(sys.argv[3]) if len(sys.argv)>3 else 40]:print('  ',t[:70],'|',u.replace('https://','')[:150])

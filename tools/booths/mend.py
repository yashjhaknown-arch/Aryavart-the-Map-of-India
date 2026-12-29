# a PDF whose copy was cut off: put the pages that are there back into a readable file. mend.py file… (writes over the file, keeps the old one as .cut)
import re,zlib,sys,os
def inflate(b):
    d=zlib.decompressobj()
    try:return d.decompress(b)
    except Exception:
        o=b'';d=zlib.decompressobj()
        for i in range(0,len(b),256):
            try:o+=d.decompress(b[i:i+256])
            except Exception:break
        return o
def mend(b):
    O={};ex=[]
    for m in re.finditer(rb'(?<![\d.])(\d{1,7})\s+(\d{1,5})\s+obj\b',b):O[int(m[1])]=m.end()
    pos=sorted(O.values());import bisect
    def body(n):
        a=O[n];i=bisect.bisect_right(pos,a);z=pos[i] if i<len(pos) else len(b);return b[a:z]
    pg=[];have=set()
    for n in list(O):
        x=body(n);h=x[:6000].split(b'stream')[0]
        if re.search(rb'/Type\s*/Page(?![a-zA-Z])',h) and b'endobj' in x:pg.append((O[n],n,x))
        if re.search(rb'/Type\s*/ObjStm',h):
            N=re.search(rb'/N\s+(\d+)',h);F=re.search(rb'/First\s+(\d+)',h);s=re.search(rb'stream\r?\n',x)
            if not(N and F and s):continue
            d=inflate(x[s.end():]);k=d[:int(F[1])].split()
            for i in range(int(N[1])):
                try:q,o=int(k[2*i]),int(k[2*i+1])
                except Exception:break
                e=int(k[2*i+3]) if 2*i+3<len(k) else len(d)-int(F[1]);t=d[int(F[1])+o:int(F[1])+e]
                if q in O or q in have or len(t)<2:continue
                have.add(q);ex.append(b'%d 0 obj\n'%q+t+b'\nendobj\n')
                if re.search(rb'/Type\s*/Page(?![a-zA-Z])',t):pg.append((O[n]+i,q,t))
    if not pg:return None,0
    # in the order of the file, but pages whose contents are missing are left out
    K=[]
    for _,n,x in sorted(pg):
        c=re.search(rb'/Contents\s*(\[[^\]]*\]|\d+\s+\d+\s+R)',x)
        if not c:continue
        r=[int(z) for z in re.findall(rb'(\d+)\s+\d+\s+R',c[1])]
        if r and any(z in O or z in have for z in r):K.append(n)
    if not K:return None,0
    # a new file from the parts that are whole
    o=bytearray(b'%PDF-1.6\n%\xe2\xe3\xcf\xd3\n');X={}
    for n in sorted(O):
        x=body(n);h=x[:3000].split(b'stream')[0]
        if re.search(rb'/Type\s*/(XRef|ObjStm|Catalog)\b',h) or re.search(rb'/Linearized',h):continue
        e=x.rfind(b'endobj');cut=e<0
        if cut:# the last object, cut off in the middle
            if b'stream' in x[:3000]:x=x+b'\nendstream\n'
            else:continue
        else:x=x[:e]
        X[n]=len(o);o+=b'%d 0 obj'%n+(b'' if x[:1] in b'\r\n ' else b'\n')+x+b'\nendobj\n'
    for t in ex:
        n=int(t.split()[0]);X[n]=len(o);o+=t
    P,C=max(X)+1,max(X)+2
    X[P]=len(o);o+=b'%d 0 obj\n<</Type/Pages/Count %d/MediaBox[0 0 842 595]/Kids[%s]>>\nendobj\n'%(P,len(K),b' '.join(b'%d 0 R'%n for n in K));X[C]=len(o);o+=b'%d 0 obj\n<</Type/Catalog/Pages %d 0 R>>\nendobj\n'%(C,P);sx=len(o)
    o+=b'xref\n0 1\n0000000000 65535 f \n'
    for n in sorted(X):o+=b'%d 1\n%010d 00000 n \n'%(n,X[n])
    o+=b'trailer\n<</Size %d/Root %d 0 R>>\nstartxref\n%d\n%%%%EOF\n'%(C+1,C,sx);return bytes(o),len(K)
if __name__=='__main__':
    import subprocess
    for f in sys.argv[1:]:
        s=f+'.cut' if os.path.exists(f+'.cut') else f;b=open(s,'rb').read();r,n=mend(b)
        if not r:print(f.split('/')[-1],'nothing to save');continue
        if s==f:os.rename(f,f+'.cut')
        open(f,'wb').write(r);t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,timeout=120).stdout;print(f.split('/')[-1],'pages',n,'words',len(t.split()),'pages with words',sum(len(p.split())>20 for p in t.split(b'\f')))

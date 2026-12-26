# vf.py : read and write a district's village file (d/<n>.json[i])
import json,gzip,numpy as np,struct
B='./';S='./site/';src=open('../tools/villages/w7.py').read();exec(src[src.index('AL=np'):src.index('def packs')])
IV=np.full(256,-1);IV[AL]=np.arange(91)
def unb(s):
    a=np.frombuffer(s.encode(),np.uint8);p=int(chr(a[0]));v=IV[a[1:]].reshape(-1,2);x=v[:,0]*91+v[:,1];b=((x[:,None]>>np.arange(12,-1,-1))&1).astype(np.uint8).ravel();b=b[:len(b)//8*8];r=np.packbits(b).tobytes();n=(len(x)*13)//8-p;return r[:n]
def rd(s):
    z=gzip.decompress(unb(s));n=struct.unpack('<I',z[:4])[0];J=json.loads(z[4:4+n]);u=np.frombuffer(z,np.uint8,offset=4+n);L=J['L'];k=sum(L);e=np.where(u<128)[0][:k];st=np.r_[0,e[:-1]+1];q=int(e[-1])+1 if k else 0
    # varints
    ln=e-st+1;val=np.zeros(k,dtype=np.float64)
    for j in range(int(ln.max()) if k else 0):m=ln>j;val[m]+=(u[st[m]+j]&127).astype(np.float64)*(128.0**j)
    val=val.astype(np.int64);val=np.where(val%2==1,-(val+1)//2,val//2);A=[];o=0
    for l in L:A.append(val[o:o+l].copy());o+=l
    return J,A,u[q:].tobytes()
def wr(J,A,bits):
    J=dict(J);J['L']=[len(a) for a in A];out=bytearray()
    for v in np.concatenate(A).tolist():
        v=v*2 if v>=0 else -v*2-1
        while True:
            c=v&127;v>>=7;out.append(c|(128 if v else 0))
            if not v:break
    h=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode();return b64(gzip.compress(struct.pack('<I',len(h))+h+bytes(out)+bits,9,mtime=0))

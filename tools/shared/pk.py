# decode / encode the site's packed files (13 bits in two characters, first character = padding bytes)
import json,gzip,numpy as np
_A=[c for c in range(33,127) if c not in(34,92,60)];AL=np.array(_A,np.uint8);_X=np.zeros(128,np.int64);_X[AL]=np.arange(91)
def dec(s):
    a=_X[np.frombuffer(s[1:].encode(),np.uint8)].reshape(-1,2);v=a[:,0]*91+a[:,1];b=((v[:,None]>>np.arange(12,-1,-1))&1).astype(np.uint8).ravel();o=np.packbits(b[:len(b)//8*8]).tobytes();return o[:(len(s)-1)//2*13//8-int(s[0])]
def enc(z):
    u=np.unpackbits(np.frombuffer(z,np.uint8));p=-len(u)%13;v=np.concatenate([u,np.zeros(p,np.uint8)]).reshape(-1,13)@(1<<np.arange(12,-1,-1));return str((len(u)+p)//8-len(z))+AL[np.c_[v//91,v%91]].tobytes().decode()
def load(f):return json.loads(gzip.decompress(dec(json.load(open(f))[0])))
def save(f,o):
    z=gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0);open(f,'w').write(json.dumps([enc(z)],separators=(',',':')))

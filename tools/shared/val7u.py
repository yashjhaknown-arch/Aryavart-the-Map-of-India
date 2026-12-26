# letters and numbers of the packed files
import gzip,numpy as np
AL=np.array([c for c in range(33,127) if c not in(34,92,60)],np.uint8);DC=np.zeros(128,int);DC[AL]=range(91)
def un(s):
  a=DC[np.frombuffer(s[1:].encode(),np.uint8)];v=a[::2]*91+a[1::2];b=((v[:,None]>>np.arange(12,-1,-1))&1).astype(np.uint8).ravel();n=len(b)//8-int(s[0]);return gzip.decompress(np.packbits(b)[:n].tobytes())

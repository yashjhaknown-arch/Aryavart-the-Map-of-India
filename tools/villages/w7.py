# repack as JSON arrays of base64 strings: roads.json {cell:[pack,ix]}, local.json f=[pack,ix]
import json,base64,os,sys,glob,pickle
B,O=sys.argv[1:3];import numpy as np
AL=np.array([c for c in range(33,127) if c not in(34,92,60)],np.uint8);assert len(AL)==91
def b64(z):  # 13 bits in two printable characters; the first character says how many padding bytes to drop
  u=np.unpackbits(np.frombuffer(z,np.uint8));p=-len(u)%13;v=np.concatenate([u,np.zeros(p,np.uint8)]).reshape(-1,13)@(1<<np.arange(12,-1,-1));return str((len(u)+p)//8-len(z))+AL[np.c_[v//91,v%91]].tobytes().decode()
def packs(items,tgt,dst):
  os.makedirs(dst,exist_ok=True);[os.remove(f) for f in glob.glob(dst+'/*')];cur=[];sz=0;n=0;ix={};S=[]
  def out(): p=f'{dst}/{n}.json';open(p,'w').write(json.dumps(cur,separators=(',',':')));S.append(os.path.getsize(p))
  for k,z in items:
    if cur and sz+len(z)>tgt: out();n+=1;cur=[];sz=0
    ix[k]=[n,len(cur)];cur.append(b64(z));sz+=len(z)
  out();return ix,S
r=json.load(open(B+'/out/roads.json'));C={}
def cells():
  for k,(p,o,n) in sorted(r.items(),key=lambda e:(e[1][0],e[1][1])):
    if p not in C: C.clear();C[p]=open(f'{B}/bin/r/{p}.bin','rb').read()
    yield k,C[p][o:o+n]
L=[(k,z) for k,z in cells()];ix,S=packs(L,1.6e6,O+'/r');json.dump(ix,open(O+'/data/roads.json','w'),separators=(',',':'));print('roads',len(S),sum(S)/2**20,max(S)/1e6)
X=sorted(pickle.load(open(B+'/out/didx9.pkl','rb')));ix,V=packs([(s,open(f'{B}/out/w9/{s}.gz','rb').read()) for s in X],1.4e6,O+'/d');t=json.load(open(O+'/data/local.json'))
DX=pickle.load(open(B+'/out/didx9.pkl','rb'))
for g in t['objects']['d']['geometries']: s=g['properties']['i'][2:];g['properties']={'i':'d-'+s if g['properties']['i'][:2]=='d-' else g['properties']['i'],'f':ix[s],**{k:v for k,v in DX[s].items() if k!='z'}}
open(O+'/data/local.json','w').write(json.dumps(t,separators=(',',':')));print('villages',len(V),sum(V)/2**20,max(V)/1e6)
a=0;
for i,s in enumerate(S+V):
  a+=s
  if a>60*2**20: print('split before',i if i<len(S) else f'v{i-len(S)}');a=s
print('last',a/2**20)

# counts, in the finished district files, the councils with a named head (r) and those with an election result (e) -> data/local.json
import json,gzip,struct
P='../'
def rd(i):
    b=open(f'{P}d/{i}.bin','rb').read();n=struct.unpack('<I',b[4:8])[0];z=gzip.decompress(b[8:8+n]);m=struct.unpack('<I',z[:4])[0];return json.loads(z[4:4+m])['d']
t=json.load(open(P+'data/local.json'));G=list(t['objects'].values())[0]['geometries'];ch=[]
for g in G:
    p=g['properties'];Q=rd(p['i'][2:])['g'];r=sum(1 for q in Q if q[4] or q[5] or len(q)>10 and q[10]);e=sum(1 for q in Q if q[4] or q[5])
    if r!=p['r']:ch.append((p['i'],p['r'],r));p['r']=r
    p.pop('e',None)
    if e:p['e']=e
with open(P+'data/local.json','w') as f:f.write(json.dumps(t,separators=(',',':'),ensure_ascii=False))
print(sum(g['properties']['r'] for g in G),'councils with a named head,',sum(g['properties'].get('e',0) for g in G),'with a result; counts corrected:',ch)

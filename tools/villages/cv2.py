# councils on the site -> au/cvx.pkl {state: [(district, council, latest, earlier, members, year of members, office)]}
import sys,json,gzip,struct,functools,collections as C,pickle
B='./';sys.path.insert(0,B)
from vf import unb
S='./site/';pk=functools.lru_cache(2)(lambda f:json.load(open(S+f)))
def head(s):
    z=gzip.decompress(unb(s));n=struct.unpack('<I',z[:4])[0];return json.loads(z[4:4+n])
L=json.load(open(S+'data/local.json'));G=[g['properties'] for g in L['objects']['d']['geometries']];O=C.defaultdict(list)
part=int(sys.argv[1])
for i,p in enumerate(sorted(G,key=lambda p:p['f'])):
    if i*3//len(G)!=part:continue
    s=p['i'].split('-')[1];d=head(pk(f"d/{p['f'][0]}.json")[p['f'][1]])['d'];b=d.get('b') or []
    for q in d['g']:
        q=list(q)+[0]*(11-len(q));bl=b[q[2]] if isinstance(q[2],int) and 0<=q[2]<len(b) else ''
        O[s].append((p['n'],q[0],bl if isinstance(bl,str) else str(bl),q[4],q[5],q[8] or [],q[9],q[10]))
pickle.dump(dict(O),open(B+f'au/cvx{part}.pkl','wb'));print(part,{s:len(v) for s,v in O.items()})

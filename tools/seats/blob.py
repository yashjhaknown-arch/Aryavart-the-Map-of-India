# blob.py <file> : take the round markers that a source map drew for Mahe, Yanam and the Sangha seat out of the land
import json,sys,numpy as np
B='./';sys.path.insert(0,B);import pkarc
f=sys.argv[1];t=json.load(open(f));pk=isinstance(t['arcs'],str)
if pk:t['arcs']=pkarc.unpack(t['arcs'])
sc=t.get('transform');A={}
def arc(i):
    j=~i if i<0 else i
    if j not in A:
        a=np.array(t['arcs'][j],float);A[j]=np.cumsum(a,0)*sc['scale']+sc['translate'] if sc else a
    return A[j]
SP=[(79.6,12.1),(79.98,12.1),(87.78,27.55)];n=0
def blob(p):
    P=np.vstack([arc(i) for i in p[0]]);c=(P.min(0)+P.max(0))/2
    return next((k for k,s in enumerate(SP) if abs(c[0]-s[0])<.012 and abs(c[1]-s[1])<.012 and np.ptp(P[:,1])<.14),None)
for o,G in t['objects'].items():
    for g in G['geometries'] if 'geometries' in G else [G]:
        if g.get('type')!='MultiPolygon':continue
        keep=[p for p in g['arcs'] if blob(p) is None]
        if len(keep)<len(g['arcs']) and keep:n+=len(g['arcs'])-len(keep);print(o,g['properties'].get('i') or g['properties'].get('zz'),len(g['arcs']),'->',len(keep));g['arcs']=keep
        if len(g['arcs'])==1:g['type']='Polygon';g['arcs']=g['arcs'][0]
if n:
    use=set()
    def walk(x,fn):return [walk(y,fn) for y in x] if isinstance(x,list) else fn(x)
    for o,G in t['objects'].items():
        for g in G['geometries'] if 'geometries' in G else [G]:
            if g.get('arcs'):walk(g['arcs'],lambda i:use.add(~i if i<0 else i))
    ix={j:k for k,j in enumerate(sorted(use))};drop=len(t['arcs'])-len(ix);t['arcs']=[t['arcs'][j] for j in sorted(use)]
    for o,G in t['objects'].items():
        for g in G['geometries'] if 'geometries' in G else [G]:
            if g.get('arcs'):g['arcs']=walk(g['arcs'],lambda i:~ix[~i] if i<0 else ix[i])
    if pk:t['arcs']=pkarc.pack(t['arcs'])
    json.dump(t,open(f,'w'),separators=(',',':'),ensure_ascii=False);print(f[-24:],'markers taken out',n,'arcs dropped',drop)
else:print(f[-24:],'nothing to do')

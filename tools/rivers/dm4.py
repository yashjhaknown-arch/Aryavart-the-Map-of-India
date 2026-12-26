# dams of the older list matched with those of the open map -> rv/mapdam0.pkl
import pickle,re,collections,runpy,shapely,numpy as np,difflib
O=pickle.load(open('rv/od.pkl','rb'));D=runpy.run_path('../tools/rivers/dams.py')['load']();P=np.array([(o['x']*.93,o['y']) for o in D]);q=shapely.STRtree(shapely.points(P))
YES=re.compile(r'\b(barrage|headworks?|anicut|dam|reservoir|sagar|sagara?m|project|weir|jalashaya?|jalasaya?|tank|lake|eri|cheruvu|kere|talav|talab|bandh)\b',re.I)
NO=re.compile(r'\bVCB\b|check|swe|\brcb\b|foot ?bridge|thodu|thode|chira\b|ash ?pond|dyke|saddle|spill|bund [a-z]\b|\broad\b|power ?house|head regulator|pump|colony|excluder|falls|across|cross|tractor|vented|salt|kadavu|thadayana|thadayan|coffer|wall|gate|sluice|old dam|earthen|canal|steps|ghat\b|surplus|stop dam|small|mini|nala bund|percolation|private|village|school|temple|ela\b|padi\b|come\b|thazhe|embank|earth|flank',re.I)
N=[o for o in O if o['n'] and o['n'].isascii() and YES.search(o['n']) and not NO.search(o['n'])]
key=lambda s:re.sub(r'[^a-z]','',re.sub(r'\b(dam|barrage|reservoir|project|anicut|weir|segment|the|irrigation|balancing|tank|lake|headworks?|on|of|river|major|medium|minor|lower|upper|left|right|main|complex|sri|i+)\b','',s.lower()))
G=[]
for o in sorted(N,key=lambda o:-o['km']):
    k=key(o['n'])
    g=next((g for g in G if abs(g['x']-o['x'])<.08 and abs(g['y']-o['y'])<.08 and (g['key']==k or difflib.SequenceMatcher(None,g['key'],k).ratio()>.8)),None)
    if g:g['km']+=o['km'] if re.search('segment',o['n'],re.I) else 0;g['k']+=1;continue
    G.append(dict(o,key=k,k=1))
out=[]
for o in G:
    pt=shapely.Point(o['x']*.93,o['y']);J=q.query(pt.buffer(.25));dn=[(float(np.hypot(*(P[j]-[o['x']*.93,o['y']])))*111.32,D[j]) for j in J];dn.sort(key=lambda t:t[0]);o['near']=dn[0][0] if dn else 99;same=[(round(d,1),e['n']) for d,e in dn if d<25 and o['key'] and difflib.SequenceMatcher(None,key(e['n']),o['key']).ratio()>.74]
    o['same']=same[:1];out.append(o)
A=[o for o in out if o['near']>1.2 and not o['same']]
print(len(N),len(G),'candidates',len(A))
A.sort(key=lambda o:(o['d'].split('-')[1],-o['km']));pickle.dump(A,open('rv/mapdam0.pkl','wb'))
print(' ; '.join(f"{i}:{o['n']}|{o['km']:.1f}|{o['d'][2:]}" for i,o in enumerate(A)))

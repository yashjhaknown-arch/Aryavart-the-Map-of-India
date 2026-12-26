# the Lok Sabha seat of every assembly seat -> au/ac2ls.pkl
import json,pickle
B='./'
t=json.load(open('./site/data/seats.json'));pc={g['properties']['i'] for g in t['objects']['pc']['geometries']}
L={};miss=[]
for g in t['objects']['ac']['geometries']:
    p=g['properties'];k=f"{p['i'][:2]}-ls-{p.get('c')}"
    if k in pc:L[p['i']]=k
    else:miss.append((p['i'],p.get('c')))
print(len(L),miss[:20]);pickle.dump(L,open(B+'au/ac2ls.pkl','wb'))

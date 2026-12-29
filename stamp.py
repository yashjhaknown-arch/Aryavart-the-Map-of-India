#!/usr/bin/env python3
"""Run this after changing any file of the site:   python3 stamp.py

Readers keep every file on their own device, under the version noted in index.html. A file whose
version has not changed is never fetched twice, so a change shows only once this has been run.
The version of a file is the start of its SHA-256."""
import hashlib,json,os,re,glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sha=lambda b:hashlib.sha256(b).hexdigest()[:8]
read=lambda p:open(p,'rb').read()
single=sorted(glob.glob('data/**/*.json',recursive=True)+glob.glob('[scnb]/*.json')+['b/p/i.json']+glob.glob('b/*.png')+glob.glob('b/h/*.json'))+['data/cells.bin','data/cube.bin','data/cubef.bin','data/fields.bin','data/wells.bin','data/lines.bin','data/relief.webp','data/height.webp','data/rain.webp','data/monsoon.webp','mesh.js','nature.js','research.js']
group=lambda p:re.match(r'data/(?:find|pm)/',p.replace(os.sep,'/'))
G={}
for p in [p for p in single if group(p)]:G.setdefault(group(p)[0],[]).append(p)
single=[p for p in single if not group(p)]
V={p.replace(os.sep,'/'):[sha(read(p)),max(1,round(os.path.getsize(p)/1000))] for p in single}
D=sorted(glob.glob('d/*.bin'));tag={open(p,'rb').read(4).hex() for p in D};assert len(tag)==1,'the district files do not belong together'
P=sorted(glob.glob('r/*.bin'))
S={'d/':[tag.pop(),round(sum(map(os.path.getsize,D))/len(D)/1000)],'r/':[sha(b''.join(hashlib.sha256(read(p)).digest() for p in P)+read('data/cells.bin')),40]}
for g,L in G.items():S[g]=[sha(b''.join(hashlib.sha256(read(p)).digest() for p in sorted(L))),40]
U=sorted(glob.glob('b/*.bin')+glob.glob('b/p/*.bin'));S['b/']=[sha(b''.join(hashlib.sha256(read(p)).digest() for p in U)),40]
h=open('index.html',encoding='utf-8').read()
h,n=re.subn(r'/\*v\*/.*?/\*v\*/',lambda _:f'/*v*/V={json.dumps(V,separators=(",",":"))},S={json.dumps(S,separators=(",",":"))}/*v*/',h,flags=re.S);assert n==1
h,k=re.subn(r'((?:src|href)=")((?:lib/)?[\w.-]+\.(?:js|css))(?:\?v=\w+)?"',lambda m:f'{m[1]}{m[2]}?v={sha(read(m[2]))}"',h)
open('index.html','w',encoding='utf-8',newline='').write(h)
print(len(V),'files,',len(D),'districts,',len(P),'street packs,',len(U),'booth packs and',k,'parts of the page stamped')

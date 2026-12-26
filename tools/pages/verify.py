#!/usr/bin/env python3
"""Every new piece against the old site: districts, street squares, outlines, census. python3 verify.py OLD NEW step"""
import json,gzip,sys,struct,os,hashlib
from multiprocessing import Pool
sys.path.insert(0,'.');import pk
sys.argv,(OLD,NEW,STEP)=[sys.argv[0],'','','x'],sys.argv[1:4]
from importlib import util
sp=util.spec_from_file_location('chunk','../tools/pages/chunk.py');ch=util.module_from_spec(sp);sp.loader.exec_module(ch)
def dd(j):
    i,f,e=j;b=open(f'{NEW}/d/{i[2:]}.bin','rb').read();n=struct.unpack('<I',b[4:8])[0];d=pk.dec(json.load(open(f'{OLD}/d/{f[0]}.json'))[f[1]]);x=pk.dec(json.load(open(f'{OLD}/e/{e[0]}.json'))[e[1]]) if e else b''
    return b[8:8+n]==d and b[8+n:]==x and (gzip.decompress(b[8:8+n])==gzip.decompress(d)) and (not x or gzip.decompress(b[8+n:])==gzip.decompress(x)),b[:4].hex()
def rr(j):
    f,W=j;o=json.load(open(f'{OLD}/r/{f}.json'));bad=0
    for i,p,a,l in W:
        with open(f'{NEW}/r/{p}.bin','rb') as h:h.seek(a);b=h.read(l)
        bad+=b!=pk.dec(o[i]) or not gzip.decompress(b)
    return len(W),bad
if STEP=='d':
    g=list(json.load(open(f'{OLD}/data/local.json'))['objects'].values())[0]['geometries'];J=[(x['properties']['i'],x['properties']['f'],x['properties'].get('e')) for x in g]
    with Pool(2) as p:A=p.map(dd,J,16)
    print('districts',len(A),'different',sum(not a for a,_ in A),'stamps',{s for _,s in A},'files',len(os.listdir(f'{NEW}/d')))
if STEP=='r':
    z=gzip.decompress(open(f'{NEW}/data/cells.bin','rb').read());q=0
    def v():
        global q
        r=0;s=0
        while 1:
            c=z[q];q+=1;r|=(c&127)<<s;s+=7
            if c<128:return r
    C=[v() for _ in range(v())];rd=json.load(open(f'{OLD}/data/roads.json'));W={};k=0
    for p,n in enumerate(C):
        a=0
        for _ in range(n):k+=v();l=v();f,i=rd.pop(str(k));W.setdefault(f,[]).append((i,p,a,l));a+=l
        assert a==os.path.getsize(f'{NEW}/r/{p}.bin')
    assert q==len(z)
    with Pool(2) as p:A=p.map(rr,sorted(W.items()),2)
    print('street squares',sum(a for a,_ in A),'different',sum(b for _,b in A),'left over',len(rd))
if STEP=='s':
    for name,fo in(('seats','s'),('local','n')):
        o=json.load(open(f'{OLD}/data/{name}.json'));n=json.load(open(f'{NEW}/data/{name}.json'));A=ch.unpack(o['arcs']);seen=set();bad=0
        for f in os.listdir(f'{NEW}/{fo}'):
            j=json.load(open(f'{NEW}/{fo}/{f}'));B=ch.unpack(j['arcs']);i=0
            for d,b in zip(j['i'],B):i+=d;seen.add(i);bad+=A[i]!=b
            assert len(B)==len(j['i'])
        for t in o['objects'].values():
            for g in t['geometries']:g['properties'].pop('f',None) if name=='local' else 0;g['properties'].pop('e',None) if name=='local' else 0
        E=ch.unpack(n['arcs']);S=n['transform']['scale'][0]/o['transform']['scale'][0];ends=max(max(abs(a[q][0]-S*b[q][0]),abs(a[q][1]-S*b[q][1])) for a,b in zip(A,E) for q in(0,-1))
        print(name,'borders in full',len(seen),'of',len(A),'different',bad,'places and figures the same',o['objects']==n['objects'],'largest shift of a corner, in old grid steps',ends)
if STEP=='c':
    rd=lambda f:json.loads(gzip.decompress(pk.dec(json.load(open(f'{OLD}/data/{f}.json'))[0])))
    a,b=rd('census'),rd('since');T={i:{**{k:v[n] for k,v in a['v'].items()},**{k:v[n] for k,v in b['v'].items()}} for n,i in enumerate(a['i'])};bad=0
    for f in os.listdir(f'{NEW}/c'):
        j=json.load(open(f'{NEW}/c/{f}'))
        for n,i in enumerate(j['i']):x={k:v[n] for k,v in j['v'].items()};bad+=T[i]!={k:x.get(k) for k in T[i]} or any(v is not None for k,v in x.items() if k not in T[i]);seen=globals().setdefault('SEEN',{});seen[i]=seen.get(i,0)+1
    print('census rows',len(T),'different',bad,'missing',len(set(T)-set(SEEN)),'in two files',sum(v>1 for v in SEEN.values()))

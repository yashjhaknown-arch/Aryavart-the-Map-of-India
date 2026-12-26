# put the corrected district files into the packs at the same places, and the new counts into the district layer
import json,sys,os,glob,pickle,gzip,re,base64,numpy as np
B='./';S='./site/';src=open('../tools/villages/w7.py').read();exec(src[src.index('AL=np'):src.index('def packs')])
GEO=len(sys.argv)>1
t=json.load(open(B+'bak12/data/local.json'));X=pickle.load(open(B+'out/didx13.pkl','rb'));P={};E={};nd=ne=0;ch=[]
for g in t['objects']['d']['geometries']:
    p=g['properties'];s=p['i'][2:]
    for D,k,src_ in((P,p['f'],'w9n'),(E,p['e'],'xn')):
        a,i=k;f=('d' if D is P else 'e')
        if a not in D:D[a]=json.load(open(f'{B}bak12/data_{f}/{a}.json' if os.path.exists(f'{B}bak12/data_{f}') else f'{S}{f}/{a}.json'))
        D[a][i]=b64(open(f'{B}out/{src_}/{s}.gz','rb').read())
    q={k:v for k,v in X[s].items() if k!='z'};old={k:v for k,v in p.items() if k not in('i','f','e')};e=p['e'];r={'i':p['i'],'f':p['f'],**q};ex=q.get('e');r['e']=e
    if {k:v for k,v in q.items() if k!='e'}!={k:v for k,v in old.items()}:ch.append((s,{k:(old.get(k),q.get(k)) for k in set(q)|set(old) if k!='e' and old.get(k)!=q.get(k)}))
    g['properties']=r
print('districts with other counts',len(ch),ch[:3])
if GEO:
    n=json.load(open(B+'out/local13.json'));pr={g['properties']['i']:g['properties'] for g in t['objects']['d']['geometries']};G=n['objects']['d']['geometries'];o=[g['properties']['i'] for g in t['objects']['d']['geometries']];assert {('d-'+g['properties']['d']) for g in G}==set(pr) and all(g.get('type') for g in G);G={'d-'+g['properties']['d']:g for g in G}
    for i in o:G[i]['properties']=pr[i]
    n['objects']['d']['geometries']=[G[i] for i in o];t={**{k:v for k,v in t.items() if k not in('arcs','transform','objects','bbox')},'type':'Topology','arcs':n['arcs'],'transform':n['transform'],'objects':n['objects']}
for D,f in((P,'d'),(E,'e')):
    for a,L in D.items():open(f'{S}{f}/{a}.json','w').write(json.dumps(L,separators=(',',':')))
j=json.dumps(t,separators=(',',':'));open(S+'data/local.json','w').write(j);print('local.json',len(j),'was',os.path.getsize(B+'bak12/data/local.json'));tot=sum(os.path.getsize(x) for x in glob.glob(S+'**/*',recursive=True) if os.path.isfile(x));print('site',tot,'free',268435456-tot,'largest d',max(os.path.getsize(x) for x in glob.glob(S+'d/*')))

# first district map: outlines from the villages -> data/local.json
import json,sys,subprocess,glob,os
B,O=sys.argv[1:3];X=json.load(open(B+'/out/didx.json'))
subprocess.run([B+'/node/node_modules/.bin/mapshaper','-i',B+'/out/vall.geojson','name=d','snap','-clean','gap-fill-area=20km2','sliver-control=0','-dissolve','d','-simplify','weighted','14%','-o',B+'/out/local.topo.json','format=topojson','quantization=60000'],capture_output=True)
t=json.load(open(B+'/out/local.topo.json'))
for g in t['objects']['d']['geometries']:
  s=g['properties']['d'];p=X[s];P=json.load(open(f'{O}/data/v/{s}.json'))['d']['g'];M=[q[4][3]*(q[4][2]-q[4][5])/q[4][2] for q in P if q[4] and q[4][2] and q[4][5]];N=[q[4][6] for q in P if q[4]]
  g['properties']=dict(i='d-'+s,**p,**({'am':round(sum(M)/len(M),1),'ac':round(sum(N)/len(N),1)} if M else {}))
s=json.dumps(t,ensure_ascii=False,separators=(',',':'));open(O+'/data/local.json','w').write(s);print(len(t['objects']['d']['geometries']),len(s)/1e6,[g['properties'] for g in t['objects']['d']['geometries']][:2])

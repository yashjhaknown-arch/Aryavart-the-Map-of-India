M=node/node_modules/.bin/mapshaper
$M -i out/ac2.geojson out/ut.geojson combine-files snap -target '*' -merge-layers force name=all -clean overlap-rule=min-area sliver-control=0 gap-fill-area=2km2 allow-empty -simplify weighted keep-shapes ${1:-9%} \
 -each 'z=k||(i.split("-")[0]+"-"+c)' -dissolve z + name=pc -each 'zz=z.split("-")[0]' -dissolve zz + name=st -target all -filter '!k' name=ac + -filter-fields i,n,t,d,w,y,m,p,v,s,b,l,u,x,r,e,c -o out/ac2.topo.json format=topojson quantization=200000 target=ac,pc,st 2>&1 | grep -iE 'rror'
python3 - <<'P'
import json
T=json.load(open('out/ac2.topo.json'));p=json.load(open('out/pcprops.json'))
for g in T['objects']['pc']['geometries']: g['properties']=p.pop(g['properties']['z'])
T['objects']['ac']['geometries']=[g for g in T['objects']['ac']['geometries'] if g['properties'].get('i')]
print('left',list(p),{k:len(v['geometries']) for k,v in T['objects'].items()},[k for o in T['objects'].values() for k in o['geometries'] if not k.get('type')][:3]);s=json.dumps(T,ensure_ascii=False,separators=(',',':'));open('./site/data/seats.json','w').write(s);print(len(s)/1e6)
P

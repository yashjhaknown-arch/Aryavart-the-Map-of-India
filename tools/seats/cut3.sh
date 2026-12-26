
node/node_modules/.bin/mapshaper -i out12/fix.geojson snap snap-interval=0.0000015 name=all -clean overlap-rule=min-area sliver-control=0 gap-fill-area=0.05km2 allow-empty \
 -each 'z=k||(i.split("-")[0]+"-"+c)' -dissolve z + name=pc -each 'zz=z.split("-")[0]' -dissolve zz + name=st -target all -filter '!k' name=ac + -o out12/fix.topo.json format=topojson quantization=200000 target=ac,pc,st 2>&1 | tail -5

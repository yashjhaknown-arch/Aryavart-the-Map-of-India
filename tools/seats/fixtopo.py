# new shapes + old facts -> re13/data/seats.json
import json
o=json.load(open('re12/data/seats.json'));n=json.load(open('out12/fix.topo.json'));print('transform',o['transform'],n['transform'],{k:len(v['geometries']) for k,v in n['objects'].items()},'arcs',len(o['arcs']),len(n['arcs']))
A={g['properties']['i']:g for g in n['objects']['ac']['geometries']};P={g['properties']['z']:g for g in n['objects']['pc']['geometries']};S={g['properties']['zz']:g for g in n['objects']['st']['geometries']};out=dict(type='Topology',transform=n['transform'],objects={},arcs=n['arcs'])
for k,M,f in(('ac',A,lambda p:p['i']),('pc',P,lambda p:(p['i'].split('-')[0]+'-'+p['i'].split('-ls-')[1])),('st',S,lambda p:p['zz'])):
    G=[];miss=[]
    for g in o['objects'][k]['geometries']:
        q=M.get(f(g['properties'])) or (M.get(g['properties']['i']) if k=='pc' else None)
        if q is None or not q.get('type'):miss.append(f(g['properties']));q=g if q is None and not g.get('type') else q or {}
        G.append(dict(type=q.get('type'),arcs=q.get('arcs'),properties=g['properties']) if q.get('type') else dict(type=None,properties=g['properties']))
    out['objects'][k]=dict(type='GeometryCollection',geometries=G);print(k,len(G),'without shape',miss)
extra={k:[x for x in o if x not in('type','transform','objects','arcs')] for k in['top']};print(extra,o['objects']['ac'].keys());
if o.get('bbox'):out['bbox']=n.get('bbox')
json.dump(out,open('re13/data/seats.json','w'),separators=(',',':'),ensure_ascii=False)

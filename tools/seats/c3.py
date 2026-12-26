# export Lok Sabha: data/ls/<st>.json, properties for the pc layer, ac->pc numbers, union-territory polygons
import sys,pickle,json,re,collections,importlib.util,os,shapely,pandas as pd
from shapely.geometry import mapping,shape
B=sys.argv[1];O=sys.argv[2];D=B+'/dl/'
sp=importlib.util.spec_from_file_location('c4','../tools/seats/c4.py');b4=importlib.util.module_from_spec(sp);sp.loader.exec_module(b4)
S,P,A=pickle.load(open(B+'/out/p1.pkl','rb'));R=pickle.load(open(B+'/out/p4.pkl','rb'))
S.update(an='Andaman & Nicobar Islands',ch='Chandigarh',dn='Dadra & Nagar Haveli and Daman & Diu',ld='Lakshadweep',la='Ladakh')
def PP(p):
  p=p.strip();return {'nan':'IND','Communist Party of India(Marxist)':'CPM','Tipra Motha Party':'TMP','Voice of the People Party':'VPP','ICS':'IC(S)'}.get(p,p)
d=pd.read_csv(B+'/out/dist2011.csv');UT={('la',1):[3,4],('ch',1):[55],('dn',1):[494,495],('dn',2):[496],('ld',1):[587],('an',1):[638,639,640]}
def cen(p):
  if (p['st'],p['no']) in UT:
    q=d[d['District code'].isin(UT[(p['st'],p['no'])])].sum(numeric_only=True);t=q.Population;f=lambda c:round(100*q[c]/t,1)
    return dict(p=int(t),s=f('SC'),b=f('ST'),l=f('Literate'),u=round(100*q.Urban_Households/q.Households,1),x=int(round(1000*q.Female/q.Male)),r=[f(c) for c in('Hindus','Muslims','Christians','Sikhs','Buddhists','Jains')]+[round(100*(q.Others_Religions+q.Religion_Not_Stated)/t,1)])
  C=[c for _,c in p['mem'] if c];t=sum(c['pop'] for c in C);w=lambda f:round(sum(c['pop']*f(c) for c in C)/t,1);fe=sum(c['pop']*c['sr']/(1000+c['sr']) for c in C)
  return dict(p=t,s=w(lambda c:c['sc']),b=w(lambda c:c['st']),l=w(lambda c:c['lit']),u=w(lambda c:c['urb']),x=int(round(1000*fe/(t-fe))),r=[w(lambda c:c['rel'][i]) for i in range(7)])
C={(p['st'],p['no']):cen(p) for p in P};n=collections.Counter(p['st'] for p in P);tot=collections.Counter()
for k,c in C.items(): tot[k[0]]+=c['p']
print('missing cen',sum(1 for p in P for _,c in p['mem'] if not c));H={(st,v[0]):v for st,L in R.items() for v in L};NT=[];props={};rows=collections.defaultdict(list)
clean=lambda s:re.sub(r'\s*\(ex [^)]*\)','',s).strip()
for p in P:
  st,no=p['st'],p['no'];v=H[(st,no)];E=[];nm=clean(p['name']);own=S[st].replace(' and ',' And ')
  for o,k,ov in v[1]:
    w=[[re.sub(r'\s*\((w|uncontested)\)$','',a,flags=re.I),PP(q),x] for a,q,x in o['c']];ost=o['st'].replace('_',' ')
    E.append([o['y'],o['m'],o['by'],k,o['name'] if b4.N(o['name'])!=b4.N(nm) else 0,ost if ost!=own and st!='dn' else 0,o['s'],o['vv'],o['el'],o['to'],o['n'],w])
  L=E[-1];m=round(100*(L[11][0][2]-L[11][1][2])/L[7],1) if len(L[11])>1 and L[7] else 100;c=C[(st,no)]
  ty=p['type'] if p['type'] in('GEN','SC','ST') else {('dn',2):'ST',('as',1):'ST',('as',6):'ST',('as',8):'SC'}.get((st,no),'GEN')
  if p['type'] not in('GEN','SC','ST'): NT.append((st,no,p['name']))
  props[f'{st}-{no}']=dict(i=f'{st}-ls-{no}',n=nm,t=ty,w=L[11][0][1],y=L[0],m=m,v=round(100*(c['p']/(tot[st]/n[st])-1)),**c)
  pre=v[2];rows[st].append([no,[pre[3],round(pre[0]*100)] if pre else 0,E])
os.makedirs(O+'/data/ls',exist_ok=True)
for st,L in rows.items(): open(f'{O}/data/ls/{st}.json','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in L)+'\n]\n')
g=json.load(open(B+'/out/ac.geojson'))
for f in g['features']: a,b=f['properties']['i'].split('-');f['properties']['c']=A[(a,int(b))]
json.dump(g,open(B+'/out/ac2.geojson','w'))
F=[f for f in json.load(open(D+'rel/pc2024.geojson'))['features'] if f['properties']['is_constituency']];cd={'U01':'an','U02':'ch','U03':'dn','U06':'ld','U09':'la'}
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(k=f"{cd[f['properties']['state_ut_code']]}-{int(f['properties']['ls_seat_code'])}"),geometry=mapping(shapely.force_2d(shape(f['geometry']).buffer(0)))) for f in F if f['properties']['state_ut_code'] in cd]),open(B+'/out/ut.geojson','w'))
json.dump(props,open(B+'/out/pcprops.json','w'));meta=json.load(open(B+'/out/meta.json'))
json.dump(dict(states=meta['states'],ls=[dict(c=c,n=S[c],pop=tot[c],seats=n[c],avg=round(tot[c]/n[c])) for c in sorted(n,key=S.get)]),open(B+'/out/meta2.json','w'))
print(collections.Counter(v['w'] for v in props.values()).most_common());print(sum(tot.values()),[ (k,props[k]['t']) for k in props].__len__(),collections.Counter(v['t'] for v in props.values()))
print('type set by hand',NT)

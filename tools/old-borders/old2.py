# old2.py : grid of the old seats -> outlines -> out12/old/<st>.topo.json
import pickle,sys,os,json,time,subprocess,numpy as np,shapely
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
import rd4
def one(st):
    t0=time.time();rd4.TF,rd4.TMIN,rd4.TMAX=.011,.05,.34
    if st in('dl','ga','kl'):rd4.TF,rd4.TMIN=.007,.03
    if st=='py':rd4.TF,rd4.TMIN,rd4.TMAX=.003,.006,.03
    r=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));O=r['O'].astype(np.int32);h,w=O.shape;lm=np.unpackbits(r['lm'])[:h*w].reshape(h,w)>0
    G=rd4.poly(dict(st=st,M=O,x0=r['x0'],y1=r['y1'],r=r['r'],lm=lm,land=r['land'],ids=list(range(len(r['og'])))),verbose=False);F=[]
    for k,g in sorted(G.items()):
        if g is None:continue
        ps=[p for p in shapely.get_parts(g) if p.geom_type=='Polygon'];mx=max(p.area for p in ps);ps=[p for p in ps if p.area>1.2e-5 or p.area==mx or st in('dl','ga','py') and p.area>3e-7];F.append(dict(type='Feature',properties=dict(k=int(k)),geometry=json.loads(shapely.to_geojson(shapely.multipolygons(ps) if len(ps)>1 else ps[0]))))
    f=B+f'out12/old/{st}.geojson';json.dump(dict(type='FeatureCollection',features=F),open(f,'w'))
    q=subprocess.run([B+'node/node_modules/.bin/mapshaper','-i',f,'snap','snap-interval=0.0000015','name=o','-clean','overlap-rule=min-area','sliver-control=0','gap-fill-area=0.05km2','allow-empty','-o',B+f'out12/old/{st}.topo.json','format=topojson','quantization=60000' if st not in('dl','ga','py','sk','tr') else 'quantization=30000'],capture_output=True,text=True,cwd=B)
    t=json.load(open(B+f'out12/old/{st}.topo.json'));return st,'seats',len(r['og']),'drawn',len(F),'arcs',len(t['arcs']),'points',sum(map(len,t['arcs'])),q.stderr.strip()[-60:].replace('\n',' ') if q.returncode else '',round(time.time()-t0)
if __name__=='__main__':
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,sys.argv[1:],chunksize=1):print(*x,flush=True)

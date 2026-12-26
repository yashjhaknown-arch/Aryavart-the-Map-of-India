# rivers of India-WRIS: lines simplified -> rv/rivers.pkl
import os;os.chdir('rv')
import pyarrow.parquet as pq,collections as C,shapely,numpy as np,pickle,time
t0=time.time();f=pq.ParquetFile('wris/WRIS_Rivers.parquet')
T=f.read(columns=['objectid','rivname','rilcode','bacode','ba_name','sub_basin','layer','st_length(shape)','major_tributary','geometry'])
g=shapely.from_wkb(T.column('geometry').to_pylist());print('read',time.time()-t0,shapely.get_num_coordinates(g).sum())
R=[]
nm=T.column('rivname').to_pylist();la=T.column('layer').to_pylist();ln=T.column('st_length(shape)').to_pylist();ba=T.column('ba_name').to_pylist();sb=T.column('sub_basin').to_pylist();oid=T.column('objectid').to_pylist();ril=T.column('rilcode').to_pylist()
s=shapely.simplify(g,0.002);print('simplified',shapely.get_num_coordinates(s).sum(),time.time()-t0)
for i in range(len(g)):
    R.append((oid[i],nm[i],la[i],ln[i],ba[i],sb[i],ril[i],s[i]))
pickle.dump(R,open('rivers.pkl','wb'))
M=[r for r in R if r[2]=='major'];print(len(M));print(' ; '.join(f'{r[1]} {r[3]/1000:.0f} {shapely.get_num_geometries(r[7])}' for r in sorted(M,key=lambda r:-r[3])))
m=[r for r in R if r[2]!='major'];print('minor by length',[(k,sum(1 for r in m if r[3]>k*1000)) for k in(20,40,60,80,100,150,200)])
print(' ; '.join(f'{r[1]} {r[3]/1000:.0f}' for r in sorted(m,key=lambda r:-r[3])[:90]))

# the open map of the seats before 2008: outlines, numbers and names -> out12/oldmap.pkl
import pickle,json,numpy as np,shapefile,shapely,re,collections,sys
from shapely.geometry import shape
exec(open('../tools/results/nm.py').read())
B='.'
S0,seats=pickle.load(open(B+'/out/s2.pkl','rb'))
r=shapefile.Reader(B+'/dl/skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.shp',encoding='latin1')
R=[x for x in r.iterShapeRecords()];og=np.array([shapely.make_valid(shapely.simplify(shape(x.shape),.0015)) for x in R],object)
O=[(x.record['ST_CODE'],int(x.record['AC_NO']),x.record['AC_NAME']) for x in R]
pickle.dump((O,og),open(B+'/out12/oldmap.pkl','wb'))
print(r.fields);print(open(B+'/dl/skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.prj').read()[:300])
st=collections.Counter(o[0] for o in O);print(st)

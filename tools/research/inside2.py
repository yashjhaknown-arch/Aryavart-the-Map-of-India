import pickle,numpy as np,shapely,collections
from shapely.strtree import STRtree
B='work/';G,pr=pickle.load(open(B+'out12/acgeo_e.pkl','rb'));i0,i1,xy=pickle.load(open(B+'out12/ps8.pkl','rb'))[:3];G=np.array(G);ix={p['i']:j for j,p in enumerate(pr)};T=STRtree(G)
import csv
def show(s):
    j=ix[s];o=[]
    for nm,a in(('number',i0),('mended',i1)):
        k=np.flatnonzero(a==j);p=shapely.points(xy[k]);q=T.query(p,predicate='intersects');c=collections.Counter(pr[t]['i']+' '+pr[t]['n'] for t in q[1]).most_common(3);o.append((nm,len(k),len(k)-len(set(q[0])),c))
    print(s,pr[j]['n'],o)
for s in 'tn-70 rj-140 mh-180 uk-28 uk-30 uk-29 rj-161 uk-26 uk-32 gj-137 uk-27 wb-93 rj-163 rj-158 uk-33 rj-11 rj-188 mh-212 pb-88 up-154 up-329 mh-176'.split():show(s)

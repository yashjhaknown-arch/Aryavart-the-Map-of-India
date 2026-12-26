# polling stations of each seat inside every PIN area: pin5b.py <part> <parts>
import sys,pickle,numpy as np,collections
B='./';k,K=int(sys.argv[1]),int(sys.argv[2])
src=open('../tools/seats/pin5.py').read();exec(src[:src.index("G,pr=pickle.load")].replace("print(F,n,rows[:2])","0"))
import shapely
R=pickle.load(open(B+'out12/ps.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));ix={p['i']:j for j,p in enumerate(pr)}
SK={'as','jk','nl','la'};_s,_h,_p,_w=pickle.load(open(B+'out12/ps7.pkl','rb'));_ok=(_w>0)&(_s>=0)&~np.isin(np.array([q['i'].split('-')[0] for q in pr])[np.maximum(_s,0)],list(SK));r=np.c_[_p[_ok],_s[_ok]];P=np.array(r);sid=P[:,2].astype(int);T=STRtree(points(P[:,:2]));O={}
for i in range(k,n,K):
    g=geom(i)
    if g is None or g.is_empty:continue
    j=T.query(g,predicate='intersects');O[rows[i]['pincode']]=dict(collections.Counter(sid[j].tolist()))
pickle.dump(O,open(f'{B}out12/pin5b_{k}.pkl','wb'));print(k,len(O),sum(map(bool,O.values())))

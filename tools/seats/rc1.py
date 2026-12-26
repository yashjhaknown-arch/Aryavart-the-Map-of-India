# rc1.py : which seat every village and town belongs to in the redrawn outlines -> out12/rd/<st>_p.pkl {place: [(seat, weight)]}
import pickle,sys,os,numpy as np,shapely,scipy.sparse as sp
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
def one(st):
    import rd2
    D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));r=pickle.load(open(B+f'out12/rd/{st}_r.pkl','rb'));U=D['u'];N=len(U);M=r['M'];h,w=M.shape;ids=r['ids'];m=len(ids)
    g=shapely.make_valid(np.array(U.g.values,dtype=object));R=rd2.ras(g,np.arange(N),r['x0'],r['y1'],r['r'],w,h);v=(R>=0)&(M>=0);C=sp.coo_matrix((np.ones(int(v.sum())),(R[v],M[v])),shape=(N,m)).tocsr();out={};import relab;tv,_=relab.codes(st,U.tv.values,U.x.values,U.y.values);split=r['split'];tw=r['tw'];tw=np.asarray(tw.todense()) if sp.issparse(tw) else np.asarray(tw);
    RAW=os.environ.get('RAW','2')
    if RAW!='0':# people of a shared town: every station counts the same, also those entered at one point
        un,jj,w1,w0=r['un'],r['j'],r['wt'],D['s'].w.values;V=(un>=0)&(w1>0);Es=sp.coo_matrix((w1[V],(un[V],jj[V])),shape=(N,m)).toarray();k=(un>=0)&(w0>0)
        if RAW=='2':# and heaps of more than 25 at one point, near enough to their seat
            import pandas as pd
            c=pd.Series(1,index=range(len(w0))).groupby([np.round(D['s'].x.values,5),np.round(D['s'].y.values,5)]).transform('size').values;z=(w0==0)&(c>25)&(un>=0);G=np.array(D['G'],dtype=object);d=np.full(len(w0),9.);zz=np.where(z)[0];d[zz]=shapely.distance(G[jj[zz]],shapely.points(D['s'].x.values[zz],D['s'].y.values[zz]))*108;k|=z&(d<2)
        n0=sp.coo_matrix((np.ones(int(k.sum())),(un[k],jj[k])),shape=(N,m)).toarray();tw=np.where(tw>0,np.maximum(tw-Es,0)+n0,0)
    L=r['L'];ar=shapely.area(g);miss=0
    rows={}
    for u in range(N):
        a,b=C.indptr[u],C.indptr[u+1];l=C.indices[a:b];c=C.data[a:b]
        if not len(l):l=np.array([L[u]]);c=np.array([1.]);miss+=1
        s=c/c.sum()
        if split[u]:
            k=s>.004;l,s=l[k],s[k];t=tw[u][l]*1.0;t=np.where(t>0,t,.15);wt=t/t.sum()
        else:
            k=s>=.1;l,s=l[k],s[k];wt=s/s.sum()
        rows.setdefault(tv[u],[]).append((l,wt,ar[u],split[u],tw[u].sum()))
    for q,x in rows.items():# a town in several pieces: pieces weigh by their stations, else by land
        if len(x)==1:l,wt=x[0][0],x[0][1];out[q]=[(ids[k],round(float(z),4)) for k,z in zip(l,wt)];continue
        W=np.array([y[4] for y in x],float);W=W if W.sum()>0 else np.array([y[2] for y in x]);W=W/W.sum();o={}
        for (l,wt,*_),z in zip(x,W):
            for k,a in zip(l,wt):o[ids[k]]=o.get(ids[k],0)+float(a*z)
        out[q]=[(k,round(a,4)) for k,a in o.items() if a>.001]
    for q,l in relab.KEEP.items():
        if l[0][0][:2]==st:out[q]=l
    pickle.dump(out,open(B+f'out12/rd/{st}_p.pkl','wb'));return st,len(out),sum(len(v)>1 for v in out.values()),miss
if __name__=='__main__':
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,sys.argv[1:],chunksize=1):print(*x,flush=True)

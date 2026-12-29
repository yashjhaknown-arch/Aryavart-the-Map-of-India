# second half: from places with the same borders in every census to units of today -> data/hist.json, checks against the official totals of the state
import pandas as pd,numpy as np,pickle,json
B='work/';R='./'
a91,a01,a11,E,s1=pickle.load(open('hraw.pkl','rb'));P=pd.read_pickle('places.pkl');c=pd.read_pickle(B+'out/cen.pkl')[['s','kp']]
q=P[P.tv!=''].join(c,on='tv').dropna(subset=['s']);q=q[~q.tv.duplicated()];q['kp']=q.kp.fillna(0)+.001;q['w']=q.kp/q.groupby('s').kp.transform('sum')
pt=pickle.load(open(B+'out/pt.pkl','rb'));S=json.load(open(R+'data/seats.json'))['objects'];LS={g['properties']['i']:g['properties']['i'].split('-')[0]+'-ls-'+str(g['properties']['c']) for g in S['ac']['geometries'] if g['properties'].get('c')}
D=q[['s','d','w']].assign(u='d-'+q.d)[['s','u','w']].groupby(['s','u']).w.sum().reset_index()
rows=[(s,a,w*x) for s,tv,w in zip(q.s,q.tv,q.w) for a,x in (pt.get(tv) or [])]
A=pd.DataFrame(rows,columns=['s','u','w']).groupby(['s','u']).w.sum().reset_index();A['w']/=A.groupby('s').w.transform('sum').clip(lower=.5)
L=A.assign(u=A.u.map(lambda x:LS.get(x) or (x if '-ls-' in x else None))).dropna().groupby(['s','u']).w.sum().reset_index()
T=D.assign(u=D.u.str[2:4]).groupby(['s','u']).w.sum().reset_index();I=T.groupby('s').w.sum().clip(upper=1).reset_index().assign(u='in')
print({n:(len(x.u.unique()),round(x.w.sum())) for n,x in dict(D=D,A=A,L=L,T=T).items()})
al=a11.index.union(a01.index).union(a91.index);z91,z01,z11=[x.reindex(al) for x in(a91,a01,a11)]
M=pd.DataFrame(index=al)
for y,x in(('91',z91),('01',z01),('11',z11)):
    ok=(x.p>0);M['p'+y]=x.p.where(ok)
    g=ok&x.l.notna()&x.k.notna()&(x.k<=x.p);M['l'+y]=x.l.where(g);M['L'+y]=(x.p-x.k).where(g)
    h=g&x.lf.notna()&x.kf.notna();M['lf'+y]=x.lf.where(h);M['LF'+y]=(x.f-x.kf).where(h)
    M['kf'+y]=x.kf.where(g);M['km'+y]=(x.k-x.kf).where(g);M['sc'+y]=x.sc.where(ok);M['st'+y]=x.st.where(ok);M['q'+y]=x.p.where(ok&x.sc.notna())
    M['wf'+y]=x.wf.where(ok);M['f'+y]=x.f.where(ok&x.wf.notna());M['fa'+y]=(x.cl+x.al).where(ok);M['w'+y]=x.w.where(ok&x.cl.notna()&x.al.notna())
b=M.p01.notna()&M.p11.notna();M['b01']=M.p01.where(b);M['b11']=M.p11.where(b);b=M.p91.notna()&M.p01.notna();M['c91']=M.p91.where(b);M['c01']=M.p01.where(b);M['t11']=M.p11.fillna(0)
P0={1998:M.p01,2005:.6*M.p01+.4*M.p11,2013:M.p11}
for y,k in((1998,'98'),(2005,'05'),(2013,'13')):
    j=E[y].j.reindex(al);o=j.notna()&P0[y].notna()&(P0[y]>0);M['j'+k]=j.where(o);M['J'+k]=P0[y].where(o)
cp=s1.reindex(al);o=cp.secc_cons_pc_rural.notna()&M.p11.notna();M['co']=(cp.secc_cons_pc_rural*M.p11).where(o);M['CO']=M.p11.where(o);o=cp.secc_pov_rate_rural.notna()&M.p11.notna();M['po']=(cp.secc_pov_rate_rural*M.p11).where(o);M['PO']=M.p11.where(o)
def agg(X):
    m=M.reindex(X.s).to_numpy()*X.w.to_numpy()[:,None];g=pd.DataFrame(np.nan_to_num(m),columns=M.columns).groupby(X.u.to_numpy()).sum();o={}
    pct=lambda a,b,t,lo=.8:np.where((g[b]>0)&(t>=lo),100*g[a]/g[b].replace(0,np.nan),np.nan)
    t=g.t11.replace(0,np.nan);cv={'91':g.c01/g.p01.replace(0,np.nan),'01':g.b11/t,'11':1+0*t}
    p11=g.p11;p01=np.where(cv['01']>=.8,p11*g.b01/g.b11.replace(0,np.nan),np.nan);p91=np.where((cv['91']>=.8)&(cv['01']>=.8),p01*g.c91/g.c01.replace(0,np.nan),np.nan)
    o['p']=[p91,p01,p11]
    for k,a,bb in(('l','l','L'),('lf','lf','LF'),('sc','sc','q'),('st','st','q'),('wf','wf','f'),('fa','fa','w')):o[k]=[pct(a+y,bb+y,cv[y]) for y in('91','01','11')]
    o['cx']=[np.where((g['km'+y]>0)&(cv[y]>=.8),1000*g['kf'+y]/g['km'+y].replace(0,np.nan),np.nan) for y in('91','01','11')]
    o['j']=[np.where(g['J'+y]/g[z].replace(0,np.nan)>=.8,1000*g['j'+y]/g['J'+y].replace(0,np.nan),np.nan) for y,z in(('98','p01'),('05','p01'),('13','p11'))]
    o['po']=[np.where(g.PO>.3*g.p11*.5,100*g.po/g.PO.replace(0,np.nan),np.nan)];o['co']=[np.where(g.PO>.3*g.p11*.5,g.co/g.CO.replace(0,np.nan),np.nan)]
    return g.index,o,cv
OUT={}
for n,X in(('in',I),('st',T),('lo',D),('ls',L),('ac',A)):
    ix,o,cv=agg(X);OUT[n]=(list(ix),o);print(n,len(ix),{k:[int(np.isfinite(np.asarray(v,float)).sum()) for v in vs] for k,vs in o.items()})
ix,o=OUT['in'];print({k:[round(float(np.asarray(v)[0]),1) for v in vs] for k,vs in o.items()})
ix,o=OUT['st'];print(pd.DataFrame({'p91':np.asarray(o['p'][0])/1e6,'p01':np.asarray(o['p'][1])/1e6,'p11':np.asarray(o['p'][2])/1e6,'l91':o['l'][0],'l01':o['l'][1],'l11':o['l'][2],'cx01':o['cx'][1],'j13':o['j'][2],'po':o['po'][0],'co':o['co'][0]},index=ix).round(1).to_string())
pickle.dump(OUT,open('hist.pkl','wb'))

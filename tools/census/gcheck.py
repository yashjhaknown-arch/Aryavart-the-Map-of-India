# growth 2001-2011 of the places, summed by the districts of 2011, against the growth stated for the district
import sys,pickle,re,numpy as np,pandas as pd,collections as C
B='./'
AC,X,TT,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'));print(X.head(3));print(TT.head(3));print(AC.head(2))
R=pd.read_parquet(B+'shrug/pca.parquet',columns=['shrid2']);print(len(R),R.shrid2.iloc[0])
one,m=pickle.load(open(B+'au/one.pkl','rb'));print(len(m),list(m.items())[:4])
T,W=pickle.load(open(B+'au/wg.pkl','rb'));print(len(T),len(W))
rx=re.compile(r'growth rate[^.]{0,140}?([-−–+]?\d+(?:\.\d+)?) ?(?:%|per ?cent|\{\{percent)',re.I|re.S)
st={}
for d,t in T.items():
    x=W.get(t)
    if not x or not x[1]:continue
    a=[float(q.replace('−','-').replace('–','-')) for q in rx.findall(x[1])]
    if a:st[d]=a
print('stated',len(st),'more than one',sum(len(set(a))>1 for a in st.values()));pickle.dump(st,open(B+'au/stated.pkl','wb'))
print([ (d,a) for d,a in st.items() if len(set(a))>1][:30])
print('none',[d for d in T if d not in st])

# the census's own list of villages and towns: which places it counted as towns -> au/twdir.pkl
import pandas as pd,re,pickle,collections
B='./'
d=pd.read_csv(B+'dl/rel/tv/PC11_TV_DIR.csv',dtype=str,encoding_errors='replace');d.columns=['s','d','sd','c','n']
d=d[d.c.fillna('').str.fullmatch(r'\d{6}')&(d.c!='000000')];d['n']=d.n.str.strip()
d['st']=d.n.str.extract(r'\(([^()]*)\)\s*(?:\(Part\))?\s*$')[0]
print(d.st.str.replace(r'\+.*','',regex=True).str.strip().value_counts().head(40).to_dict())
ct=d[d.n.str.contains(r'\(\s*CT\b')];print('CT rows',len(ct),'codes',ct.c.nunique());t8=d[d.c>='800000'];print('8xxxxx rows',len(t8),'codes',t8.c.nunique(),t8.c.min(),t8.c.max())
print(t8.n.head(6).tolist(),t8.n.tail(6).tolist());big=t8[t8.c>'804041'];print('codes above 804041',big.c.nunique(),big.n.head(8).tolist())
both=set(ct.c)|set(t8.c[t8.c<='804041']);print('all towns',len(both))
pickle.dump({'ct':set(ct.c),'tw':set(t8.c[t8.c<='804041']),'big':dict(zip(big.c,big.n)),'d':d},open(B+'au/twdir.pkl','wb'))
print(ct.groupby('s').c.nunique().to_dict())

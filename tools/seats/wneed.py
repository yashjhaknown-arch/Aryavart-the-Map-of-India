# only the villages near the places that change -> out12/more.pkl
import pandas as pd,pickle
B='./'
W=pd.read_pickle(B+'out/w1.pkl')[['tv','tv_name','sdtname','dtname','g','x','y','st']]
C=pickle.load(open(B+'out12/cases.pkl','rb'));k={r[4][:2] for r in C}|{'br','mp','jh','up','tn','uk','pb'};q=W[W.st.isin(k)];M=[]
t=W[W.tv.astype(str)>='800000']
for n,y in(('Mirzapur-cum','up-396'),('Karaikkudi','tn-184'),('Gudiyatham','tn-46'),('Tirupathur','tn-50'),('Kotdwara','uk-41'),('Qadian','pb-6')):
    z=t[(t.st==y[:2])&t.tv_name.astype(str).str.startswith(n)];print(n,z[['tv','tv_name','x','y']].drop_duplicates('tv').values.tolist());M.append((n,y,z.tv.iloc[0]))
import collections
print(M);pickle.dump(M,open(B+'out12/more.pkl','wb'))
# only the villages near the places that change
import json,sys,numpy as np
q.to_pickle(B+'out12/wneed.pkl');print(len(q),k)

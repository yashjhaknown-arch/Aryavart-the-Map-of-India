# right district for every place: the government's list first, else the 2011 sub-district -> out12/dplan.pkl
import json,pickle,collections,pandas as pd,re,difflib,numpy as np
from scipy.spatial import cKDTree
B='./'
l=json.load(open('./site/data/local.json'));o=l['objects'][list(l['objects'])[0]]['geometries'];nm={g['properties']['i'][2:]:g['properties']['n'] for g in o};K=pickle.load(open(B+'out/key.pkl','rb'));W={}
for s,(tv,_) in K.items():
    for q in tv:
        if q and q!='000000':W.setdefault(q,[]).append(s)
w=pd.read_pickle(B+'out12/w1s.pkl');w['tv']=w['tv'].astype(str) if 'tv' in w else w.index.astype(str);w=w.drop_duplicates('tv').reset_index(drop=True);C=pd.read_pickle(B+'out/cen.pkl');C=C[~C.index.duplicated()] if C.index.name=='tv' or 'tv' not in C else C.drop_duplicates('tv').set_index('tv');kp=C.kp.fillna(0).to_dict()
w['D']=w.pc11_d_id.astype(str);w['s']=[W[t][0] if len(W.get(t,()))==1 else None for t in w.tv];q=w[w.s.notna()].copy()
f=lambda s:re.sub('[^a-z]','',re.sub(r'\(.*?\)','',str(s).lower()))
al={('rj','ganganagar'):'rj-sri-ganganagar'};names={}
for (st,lg),g in q[(q.lg!='')&q.lg.notna()].groupby(['st','lg']):
    c=g.s.value_counts();best=c.index[0];r=max(difflib.SequenceMatcher(None,f(lg),f(x)).ratio() for x in(nm[best],best[3:],re.sub(r'.*\((.*)\).*',r'\1',nm[best])));al_=max(((difflib.SequenceMatcher(None,f(lg),f(n)).ratio(),s) for s,n in nm.items() if s[:2]==st),default=(0,None));names[st,lg]=(best,round(r,2),len(g),round(c.iloc[0]/len(g),2),al_[1],round(al_[0],2))
odd={k:v for k,v in names.items() if v[1]<.75 or v[0]!=v[4]};print('names that need a look');[print(k,v) for k,v in odd.items()]
pickle.dump(names,open(B+'out12/dnames.pkl','wb'))

import pandas as pd,numpy as np,pickle,collections,json,re,sys
A,G=pickle.load(open('cands.pkl','rb'))
T=pd.read_csv('../dl/tcpd__tcpd-ld-data-archive/downloads/All_States/All_States_AE.csv.gz',low_memory=False,usecols=['State_Name','Year','Party','Votes','Sex','Poll_No','Constituency_No','Position'])
T=T[T.Poll_No==0];T['State_Name']=T.State_Name.str.replace('_',' ')
c=pickle.load(open('../out12/con12.pkl','rb'));K=collections.Counter()
for x in c:
    if not x['by']:K[x['st'].replace('_',' '),x['y'],x['m']]+=max(0,x['vv'])
AN={'Sourastra':'Saurashtra','Travancore Cochin':'Travancore-Cochin','Madras':'Tamil Nadu','Mysore':'Karnataka','Goa Daman & Diu':'Goa'}
a=A.groupby(['state','year']).votes.sum();t=T.groupby(['State_Name','Year']).Votes.sum();out={};miss=[]
V=collections.Counter()
for (s,y,m),v in K.items():V[s,y]+=v
for (s,y),v in V.items():
    ok=None
    for src,D,ks in(('a',a,[(s,y),(AN.get(s,s),y),(s,y-1),(AN.get(s,s),y-1)]),('t',t,[(s,y),(AN.get(s,s),y)])):
        for k in ks:
            if k in D.index and v and abs(D[k]/v-1)<.03:ok=(src,k);break
        if ok:break
    if ok:out[s,y]=ok
    else:miss.append((s,y,v,[(k,int(D[k])) for D in(a,t) for k in((s,y),(AN.get(s,s),y),(s,y-1)) if k in D.index][:3]))
print(len(out),'matched',collections.Counter(v[0] for v in out.values()),'missing',len(miss));[print(m) for m in miss]
pickle.dump((out,T),open('trk.pkl','wb'))

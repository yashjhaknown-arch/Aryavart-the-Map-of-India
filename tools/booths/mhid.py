# every scanned Maharashtra sheet: assembly or Lok Sabha 2024, and which seat its column sums belong to
import sys,json,pickle,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'work/n75/code')
from mhtyped import ident
S='work/';L=json.load(open(S+'n75/mh_list.json'));P=pickle.load(open(S+'b14/par_mh24q.pkl','rb'));o={}
for i,d in sorted(P.items()):
    x=L[i-1];B=d['B']
    if len(B)<8:print(i,x[1],x[3][:34],'booths',len(B),'too little');continue
    a=ident(B);o[i]=a;g=a[0]
    ok=g[0]<.02 and .8<g[2]<1.03 and a[1][0]>3*g[0]
    if not ok or (x[1] and x[1]!=g[1]):print(i,x[1],x[2][:12],x[3][:30],'booths',len(B),'bad',len(d['bad']),'un',d['un'],'fits',a)
json.dump(o,open(S+'n75/mhid.json','w'));print(len(o),'clear',sum(a[0][0]<.02 and .8<a[0][2]<1.03 for a in o.values()))

# old4.py : puts the old Lok Sabha seats (numbers, names, winners) into the files of the old seats and copies them to the site
import pickle,json,os,collections,re
B='./';OUT='./site/data/old/'
from old3 import CODE
PC=pickle.load(open(B+'out12/old/pc4.pkl','rb'));LS=pickle.load(open(B+'out12/old/ls_h.pkl','rb'));tot=0
import shapefile
TY={(r['ST_CODE'],int(r['PC_NO'])):r['PC_TYPE'] if 'PC_TYPE' in r.as_dict() else '' for r in shapefile.Reader(B+'dl/skthewimp__india-constituency-maps/pre2008/parliamentary/india_parliamentary.shp',encoding='latin1').iterRecords()}
for st,c in CODE.items():
    d=json.load(open(B+f'out12/old/{st}.json'));R,P=PC[c];pi={p:i for i,p in enumerate(d['p'])};use=set()
    for g in d['objects']['o']['geometries']:
        q=g['properties'];q['c']=R[q['i']];use.add(q['c'])
    def pid(p):
        if p not in pi:pi[p]=len(d['p']);d['p'].append(p)
        return pi[p]
    L={}
    for j in sorted(use):
        nm,h=LS[st].get(j,(P[j],[]));t=TY.get((c,j),'');L[j]=[nm,t if t in('SC','ST') else '',[v for y,p in h for v in(y-1900,pid(p))]]
    d['l']=L;f=OUT+st+'.json';json.dump(d,open(f,'w'),separators=(',',':'),ensure_ascii=False);tot+=os.path.getsize(f);print(st,len(L),os.path.getsize(f),list(L.items())[:1])
print(tot)

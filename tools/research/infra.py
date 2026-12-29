# railway stations (DataMeet, CC0) and village roads built under PMGSY (SHRUG) -> data/rail.json, data/pm/<st>.json
import json,math,pickle,pandas as pd,collections,os,re,shutil
B='work/';R='./'
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:math.log(math.tan(math.pi/4+y*rad/2));y0=my(37.3);pr=lambda x,y:((x-68)*rad*sc,(y0-my(y))*sc)
F=json.load(open('src/rail_stations.json'))['features'];S=[]
for f in F:
    g=f['geometry'];n=(f['properties'].get('name') or '').strip()
    if not g or not n:continue
    x,y=g['coordinates'][:2]
    if not(68<x<97.6 and 6<y<37.3):continue
    a,b=pr(x,y);S.append((round(a*100),round(b*100),re.sub(r'\s+',' ',n.title() if n.isupper() else n),f['properties'].get('code') or ''))
S=sorted(set(S));px=py=0;X=[];Y=[]
for a,b,n,c in S:X.append(a-px);Y.append(b-py);px,py=a,b
json.dump({'x':X,'y':Y,'n':'|'.join(s[2].replace('|','/') for s in S),'c':'|'.join(s[3] for s in S)},open(R+'data/rail.json','w'),ensure_ascii=False,separators=(',',':'));print(len(F),len(S),os.path.getsize(R+'data/rail.json'),S[4000:4003])
d=pd.read_parquet(B+'out/pmgsy.parquet');cen=pickle.load(open(B+'out/cen.pkl','rb'));P=pd.read_pickle('places.pkl');P['s']=P.tv.map(cen.s);print('matched',P.s.isin(d.index).sum(),'road rows',len(d))
Q=P[P.s.isin(d.index)&~P.t];E=d.loc[Q.s];y=lambda v:int(str(v)[:4]) if v is not None and str(v)[:2] in('19','20') else 0;k=lambda v:round(float(v),1) if v==v and v is not None else 0
print(E.describe().to_string());O=collections.defaultdict(lambda:collections.defaultdict(dict));n=collections.Counter()
for dd,ix,a,b,c,e,s in zip(Q.d,Q.ix,E.road_comp_date_new,E.road_comp_date_upg,E.road_length_new,E.road_length_upg,E.road_sanc_year_new):
    r=[y(a),k(c),y(b),k(e),0 if y(a) or s!=s else int(s)]
    while r and not r[-1]:r.pop()
    if r:O[dd[:2]][dd[3:]][str(ix)]=r;n[len(r)]+=1
shutil.rmtree(R+'data/pm',ignore_errors=True);os.makedirs(R+'data/pm');z=[]
for s,o in O.items():t=json.dumps(o,separators=(',',':'));open(R+f'data/pm/{s}.json','w').write(t);z.append((len(t),s))
print(len(z),sum(a for a,_ in z)/1e6,max(z),n)

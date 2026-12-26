# tap water by district (Jal Jeevan Mission): the ministry's districts joined to those of the map -> out/tap.pkl
import json,re,collections
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from rapidfuzz import fuzz
A=json.load(open('dl6/st-BindDistrictMap-0-1.json'))['d'];B={x['KeyValue']:x for x in json.load(open('dl6/st-BindDistrictMap-1-1.json'))['d']};S=json.load(open('dl6/st-BindDistrictMap-0-0.json'))['d']
from topo import feats
Z=list(feats('./site/data/local.json'));ge=[z[1] for z in Z];P=[z[0] for z in Z];print(len(A),len(B),len(S),len(P),ge[0].bounds)
k=lambda s:re.sub(r'[^a-z]','',s.lower().replace('&','and').replace('district',''))
T=STRtree(ge)
bad=[];hit=collections.defaultdict(list)
for a in A:
    try:p=Point(float(a['Long']),float(a['Lat']))
    except: p=None
    c=[] if p is None else sorted(((ge[i].distance(p),i) for i in T.query(p.buffer(1.2))),key=lambda x:x[0])[:14]
    r=sorted(((fuzz.ratio(k(a['Name']),k(P[i]['n']))-d*25,d,i) for d,i in c),reverse=True)
    if r and (fuzz.ratio(k(a['Name']),k(P[r[0][2]]['n']))>=78): hit[r[0][2]].append(a)
    else: bad.append((a['KeyValue'],a['Name'],a['Lat'],a['Long'],a['Total'],a['Per'],[P[i]['n'] for _,i in c[:3]]))

free={i for i in range(len(P)) if i not in hit}
AL={'Y.S.R.':'YSR Kadapa','Ntr':'NTR','Pashchim Champaran':'West Champaran','Purbi Champaran':'East Champaran','Kachchh':'Kutch','Baleshwar':'Balasore','Sonepur':'Subarnapur','Pondicherry':'Puducherry','S.A.S Nagar':'Sahibzada Ajit Singh Nagar','Kheri':'Lakhimpur Kheri','Uttar Bastar Kanker':'Kanker','Dakshin Bastar Dantewada':'Dantewada','Manendragarh-Chirmiri-Bharatpur(M C B)':'Manendragarh','Leh Ladakh':'Leh','Karimganj':'Sribhumi','Ahmednagar':'Ahilyanagar','Korea':'Koriya','Balodabazar-Bhatapara':'Baloda Bazar','Balrampur-Ramanujganj':'Balrampur','Kamrup Metro':'Kamrup Metropolitan'}
nm=lambda t:re.sub(r'\(.*?\)','',t)
left=[]
for b in bad:
    a=next(x for x in A if x['KeyValue']==b[0]);n=AL.get(a['Name'],nm(a['Name']));L=sorted(((max(fuzz.ratio(k(n),k(nm(P[i]['n']))),fuzz.ratio(k(n),k(' '.join(re.findall(r'\((.*?)\)',P[i]['n'])))) if '(' in P[i]['n'] else 0),i) for i in free),reverse=True)
    if L and L[0][0]>=84: hit[L[0][1]].append(a);free.discard(L[0][1]);(L[0][0]<100) and print('~',a['Name'],P[L[0][1]]['i'],round(L[0][0]))
    else: left.append((a['KeyValue'],a['Name'],a['Lat'],a['Total'],P[L[0][1]]['i'] if L else '',round(L[0][0]) if L else 0))
print(len(hit));[print(x) for x in left];print('no figure',[P[i]['i'] for i in free])
import pickle;pickle.dump(([ (P[i]['i'],[x['KeyValue'] for x in v]) for i,v in hit.items()],left),open('out/tap.pkl','wb'))

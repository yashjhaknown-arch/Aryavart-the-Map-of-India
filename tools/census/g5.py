# match the growth stated for a district with the 2011 people it speaks of
import pickle,re,pandas as pd,collections as C
B='./'
T,W=pickle.load(open(B+'au/wg.pkl','rb'));Q,W2=pickle.load(open(B+'au/wg2.pkl','rb'))
P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id').pc11_pca_tot_p.to_dict()
one,m=pickle.load(open(B+'au/one.pkl','rb'))
rg=re.compile(r'growth rate[^.]{0,140}?([-−–+]?\d+(?:\.\d+)?) ?(?:%|per ?cent|\{\{percent)',re.I|re.S);rn=re.compile(r'(?<![\d.,])(\d{1,3}(?:,\d{2,3})+|\d{5,8})(?![\d,])')
def clean(x):x=re.sub(r'<ref[^>]*/>','',x);x=re.sub(r'<ref.*?</ref>','',x,flags=re.S);return re.sub(r'&nbsp;',' ',x)
def says(x,p):   # growth rates in a text that speaks of p people (within 0.6 %)
    x=clean(x);o=[]
    for g in rg.finditer(x):
        w=x[max(0,g.start()-1500):g.start()+300]
        n=[int(v.replace(',','')) for v in rn.findall(w)]
        if any(abs(v/p-1)<=.006 for v in n):o.append(float(g[1].replace('−','-').replace('–','-')))
    return o
S={};why=C.Counter()
for d,q in m.items():
    x=W.get(T.get(d));p=P.get(q)
    if q is None or not x or not x[1]:why['no page']+=1;continue
    a=says(x[1],p);why['same people' if a else 'no growth with the same people']+=1
    if a:S[q]=a
print(why);why=C.Counter()
import json
N={g['properties']['i'][2:]:g['properties']['n'] for g in json.load(open('./site/data/local.json'))['objects']['d']['geometries']}
OLD=['Warangal district','Bardhaman district','Jaintia Hills district','Thane district','Tirap district','Lohit district','Karbi Anglong district','Kancheepuram district','Vellore district','Tirunelveli district','Viluppuram district']
for q,ds in Q.items():
    a=[]
    for t in [N[d]+' district' for d in ds]+OLD:
        x=W2.get(t)
        if x and x[1]:a+=says(x[1],P[q])
    a=sorted(set(a));why['found' if len(a)==1 else 'several' if a else 'not found']+=1
    if len(a)==1:S[q]=a
print(why,len(S));pickle.dump(S,open(B+'au/says.pkl','wb'))
print('unclear',[(q,a) for q,a in S.items() if len(set(a))>1][:20])

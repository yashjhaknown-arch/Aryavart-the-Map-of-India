# growth 2001-2011 of the split districts, from what the unchanged ones leave -> au/g4.pkl
import pickle,numpy as np,pandas as pd,collections as C
B='./'
keep,G,out=pickle.load(open(B+'au/g3.pkl','rb'))
P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id');S=P.pc11_state_id
CODE=dict(zip([1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,19],'jk hp pb ch uk hr dl rj up br sk ar nl mn mz tr ml as jh od cg mp gj dn dn mh ap ka ga ld kl tn py an wb'.split()))
off=dict(up=20.2,br=25.4,mh=16.0,wb=13.8,mp=20.3,rj=21.3,tn=15.6,gj=19.3,ka=15.6,od=14.0,jh=22.4,kl=4.9,pb=13.89,cg=22.6,hr=19.9,dl=21.2,uk=18.8,hp=12.9,tr=14.8,ml=27.9,mn=24.5,nl=-.6,ga=8.2,ar=26.0,py=28.1,mz=23.5,ch=17.2,sk=12.9,an=6.9,ld=6.3,ap=10.98,jk=23.6)
off['as']=17.1
inv={q:d for d,(t,s,w,c,q) in out.items()}
G['s']=[CODE.get(S.get(q)) for q in G.index]
good={};row=[]
for q,r in G.iterrows():
    d=inv.get(q)
    if d in keep:good[q]=abs(r.g-keep[d])<=1 and r.c>=.93
    elif d:good[q]=False
    else:good[q]=None
Z=[]
for s,g in G.groupby('s'):
    o=off.get(s);tot=100*(g.p1.sum()/g.p0.sum()-1)
    # what is left for the split districts once the proved ones are taken away
    pq=P.pc11_pca_tot_p[S.map(CODE)==s];pall=pq.sum();p0off=pall/(1+o/100) if o is not None else None
    k=[q for q in g.index if good[q]];rest=[q for q in g.index if good[q] is None];uns=[q for q in g.index if good[q] is False]
    Z.append((s,o,round(tot,2),round(g.p1.sum()/pall,3),len(k),len(rest),len(uns)))
for z in Z:print(*z)
pickle.dump((good,G),open(B+'au/g4.pkl','wb'))
print(C.Counter(good.values()))

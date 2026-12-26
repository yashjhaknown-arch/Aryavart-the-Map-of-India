# old Lok Sabha seats put together from their old assembly seats (lined-up map), against the drawn Lok Sabha map
import pickle,sys,glob,collections,numpy as np,shapely,shapefile
B='.';sys.path.insert(0,B)
from same12 import same
f=B+'/dl/skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.shp';pc={}
for r in list(shapefile.Reader(f,encoding='latin1').iterRecords())+list(shapefile.Reader(B+'/dl12/jk/S09_AC.shp',encoding='latin1').iterRecords()):
    pc[r['ST_CODE'],int(r['AC_NO'])]=(int(r['PC_NO'] or 0),r['PC_NAME'])
S,ls,_=pickle.load(open(B+'/out/p1.pkl','rb'));o,PO,b=pickle.load(open(B+'/out12/pre12.pkl','rb'));PRE=o['ls'];U=collections.defaultdict(list);nm={}
for g in glob.glob(B+'/out12/og_*.pkl'):
    for c,no,n_,sh in pickle.load(open(g,'rb')):
        k=pc.get((c,no))
        if k and k[0]:U[c,k[0]].append(sh);nm[c,k[0]]=k[1]
nm['S12',18],nm['S12',19]='Bhopal','Hoshangabad'
U={k:shapely.union_all(v) for k,v in U.items()};import over;out={};dif=[]
for x in ls:
    c=over.code[x['st']];g=x['g'];L=sorted(((round(float(shapely.area(shapely.intersection(g,h))/g.area),3),k[1],nm[k]) for k,h in U.items() if k[0]==c and h.intersects(g)),reverse=True);L=[l for l in L if l[0]>.03];out[x['st'],x['no']]=L
    P=[(p[0],p[3] if (p[1],p[2]) not in(('S12',18),('S12',19)) else nm[p[1],p[2]]) for p in PRE.get((x['st'],x['no']),[])[:3]]
    if L and P and not same(L[0][2],P[0][1]) or bool(L)!=bool(P):dif.append(f"{x['st']}-{x['no']} {x['name'].title()}: from assembly seats {[(l[2],l[0]) for l in L[:3]]} | drawn map {[(p[1],round(p[0],2)) for p in P]}")
pickle.dump((out,nm),open(B+'/out12/lspre.pkl','wb'));print(len(U),len(out),len(dif));print('\n'.join(dif))

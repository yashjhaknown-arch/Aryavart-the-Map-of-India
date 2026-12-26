# oldls.py : who won the old Lok Sabha seats, by the numbers of the old map -> out12/old/ls_h.pkl {st: {no: [[year, party]]}}
import pickle,collections,sys,numpy as np
B='./';sys.path.insert(0,B)
from ali import sm
from fam import fam
from scipy.optimize import linear_sum_assignment as lsa
import shapefile
CODE=dict(ap='S01',ts='S01',**{'as':'S03'},br='S04',ga='S05',gj='S06',hr='S07',hp='S08',jk='S09',ka='S10',kl='S11',mp='S12',mh='S13',ml='S15',mz='S16',od='S18',pb='S19',rj='S20',sk='S21',tn='S22',tr='S23',up='S24',wb='S25',cg='S26',uk='S28',dl='U05',py='U07')
SRC=dict(ap=['Andhra_Pradesh'],ts=['Andhra_Pradesh'],**{'as':['Assam']},br=['Bihar'],ga=['Goa','Goa_Daman_&_Diu'],gj=['Gujarat'],hr=['Haryana'],hp=['Himachal_Pradesh'],jk=['Jammu_&_Kashmir'],ka=['Karnataka'],kl=['Kerala'],mp=['Madhya_Pradesh'],mh=['Maharashtra'],ml=['Meghalaya'],mz=['Mizoram'],od=['Odisha'],pb=['Punjab'],rj=['Rajasthan'],sk=['Sikkim'],tn=['Tamil_Nadu'],tr=['Tripura'],up=['Uttar_Pradesh'],wb=['West_Bengal'],cg=['Chhattisgarh','Madhya_Pradesh'],uk=['Uttarakhand','Uttar_Pradesh'],dl=['Delhi'],py=['Puducherry'])
C=pickle.load(open(B+'out/conp.pkl','rb'));Y=collections.defaultdict(dict);BY=collections.defaultdict(list)
for c in C:
    if c['by']:BY[c['st']].append(c)
    else:Y[c['st'],c['y']][c['no']]=c
PC4=pickle.load(open(B+'out12/old/pc4.pkl','rb'));Q={c:v[1] for c,v in PC4.items()};Q['S12'][18],Q['S12'][19]='Bhopal','Hoshangabad' # the open map has these two names the wrong way round
OUT={};bad=[];MG_={}
mg=lambda c:100.*(c['c'][0][2]-c['c'][1][2])/c['vv'] if len(c['c'])>1 and c.get('vv') else (100. if len(c['c'])==1 else None)
for st,code in CODE.items():
    A=sorted(Q[code].items());H=collections.defaultdict(dict);NM=collections.defaultdict(collections.Counter)
    end=2023 if st in('as','jk') else 2008
    for s in SRC[st]:
        for (z,y),L in sorted(Y.items()):
            if z!=s or not 1977<=y<=end:continue
            M=sorted(L.items());S=np.array([[sm(a[1],c['name'])+(.12 if a[0]==n and len(L)==len(A) else 0) for n,c in M] for a in A]);i,j=lsa(-S)
            for p,q in zip(i,j):
                n,c=M[q];same=len(L)==len(A) and A[p][0]==n
                if S[p,q]>.66 or same:
                    if S[p,q]<.8:bad.append((st,y,A[p],n,c['name'],round(float(S[p,q]),2)))
                    if c['c']:H[A[p][0]][y]=fam(c['c'][0][1],y,st);MG_[st,A[p][0]]=mg(c);NM[A[p][0]][c['name']]+=1
                else:bad.append((st,y,A[p],'none',c['name'],round(float(S[p,q]),2)))
        for c in BY[s]:
            if not 1977<=c['y']<=end:continue
            k=max(((sm(n,c['name']),no) for no,n in A),default=(0,0))
            if k[0]>.85 and c['c'] and c['y'] not in H[k[1]]:H[k[1]][c['y']]=fam(c['c'][0][1],c['y'],st)
    OUT[st]={no:(NM[no].most_common(1)[0][0] if NM[no] else nm,sorted(H[no].items())) for no,nm in A}
    print(st,len(A),collections.Counter(y for no in H for y in H[no]).most_common(20))
print(len(bad));print(sorted({(b[0],b[2],b[4]) for b in bad})[:70])
pickle.dump(OUT,open(B+'out12/old/ls_h.pkl','wb'))
pickle.dump(MG_,open(B+'out12/old/ls_m.pkl','wb'));print(len(MG_),'margins')

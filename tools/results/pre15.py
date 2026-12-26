# like pre14.pkl, but by people and on the corrected old borders (out12/old/<st>_z.pkl) -> out12/x14/pre15.pkl
import pickle,sys,numpy as np
B='./';sys.path.insert(0,B)
from old3 import CODE
a,PO,b=pickle.load(open(B+'out12/x14/pre14.pkl','rb'));PR=dict(a['ac']);PO=dict(PO);n=0
for st,c in CODE.items():
    Z,A,ids,_=pickle.load(open(B+f'out12/old/{st}_z.pkl','rb'));o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));og=o['og'];O=o['O'];p=Z/np.maximum(Z.sum(1,keepdims=True),1e-9);q=Z/np.maximum(Z.sum(0,keepdims=True),1e-9)
    for k,i in enumerate(ids):
        s,no=i.split('-')
        if s!=st or (s,int(no)) not in PR:continue
        L=sorted(((round(float(p[k,j]),3),og[j][0],og[j][1],og[j][2],round(float(q[k,j]),3),round(float(p[k,j])*.8,3)) for j in np.nonzero(p[k]>.03)[0]),reverse=True)
        if s=='jk':L+=[l for l in PR[s,int(no)] if l[1]!=c]
        if L:PR[s,int(no)]=L;n+=1
    g=O>=0;yy,xx=np.nonzero(g);P=np.load(B+f'out12/old/{st}_p.npy')[g]+1e-4;v=O[g];m=len(og);w=np.bincount(v,P,minlength=m);X=np.bincount(v,P*xx,minlength=m)/np.maximum(w,1e-9);Y=np.bincount(v,P*yy,minlength=m)/np.maximum(w,1e-9)
    for j,r in enumerate(og):
        if w[j]>0 and ('ac',r[0],r[1]) in PO and not(st=='py' and r[1] in(28,29)):
            if st in('ap','ts') and w[j]<300:continue
            PO['ac',r[0],r[1]]=(PO['ac',r[0],r[1]][0],float(o['x0']+X[j]*o['r']),float(o['y1']-Y[j]*o['r']))
pickle.dump(({**a,'ac':PR},PO,b),open(B+'out12/x14/pre15.pkl','wb'));print('seats',n)

# old map number -> number in each election's own list. Same numbers where they agree, else the two lists are walked in order by name
import pickle,sys,collections,numpy as np,difflib,re
B='.';exec(open('../tools/results/nm.py').read())
CON=pickle.load(open(B+'/out12/con12.pkl','rb'));O,og=pickle.load(open(B+'/out12/oldmap.pkl','rb'))
fam={'S01':['Andhra_Pradesh'],'S02':['Arunachal_Pradesh'],'S03':['Assam'],'S04':['Bihar'],'S05':['Goa'],'S06':['Gujarat'],'S07':['Haryana'],'S08':['Himachal_Pradesh'],'S10':['Karnataka'],'S11':['Kerala'],'S12':['Madhya_Pradesh'],'S13':['Maharashtra'],'S14':['Manipur'],'S15':['Meghalaya'],'S16':['Mizoram'],'S17':['Nagaland'],'S18':['Odisha'],'S19':['Punjab'],'S20':['Rajasthan'],'S21':['Sikkim'],'S22':['Tamil_Nadu'],'S23':['Tripura'],'S24':['Uttar_Pradesh'],'S25':['West_Bengal'],'S26':['Chhattisgarh','Madhya_Pradesh'],'S27':['Jharkhand','Bihar'],'S28':['Uttarakhand'],'U05':['Delhi'],'U07':['Puducherry'],'S09':['Jammu_&_Kashmir']}
q=lambda s:re.sub('(.)\\1',r'\1',re.sub('[AEIOUYH]','',n(s)))[:9]
def sm(a,b):
    a0,b0=n(a),n(b);a1,b1=q(a),q(b);return max(difflib.SequenceMatcher(None,a0[:12],b0[:12]).ratio(),difflib.SequenceMatcher(None,a1,b1).ratio() if min(len(a1),len(b1))>2 else 0)
def align(A,L):         # A,L: [(no,name)] sorted; gives {no in A: no in L}
    m=len(A);k=len(L);S=np.zeros((m,k));
    for i,(x,a) in enumerate(A):
        for j,(y,b) in enumerate(L):
            if abs(j-i*k/m)<max(45,.3*k) or k>m*1.2:
                s=sm(a,b);S[i,j]=s-.55 if s>.62 else 0
    D=np.zeros((m+1,k+1))
    for i in range(m-1,-1,-1):
        for j in range(k-1,-1,-1):D[i,j]=max(D[i+1,j],D[i,j+1],D[i+1,j+1]+S[i,j] if S[i,j]>0 else 0)
    i=j=0;R={}
    while i<m and j<k:
        if S[i,j]>0 and D[i,j]==D[i+1,j+1]+S[i,j]:R[A[i][0]]=L[j][0];i+=1;j+=1
        elif D[i,j]==D[i+1,j]:i+=1
        else:j+=1
    return R
def job(c):
    A=sorted((int(no),nm) for s,no,nm in O if s==c)
    if c=='S09':
        import shapefile;A=sorted((int(x['AC_NO']),x['AC_NAME']) for x in shapefile.Reader(B+'/dl12/jk/S09_AC.shp',encoding='latin1').iterRecords())
    out={}
    for st in fam[c]:
        E=collections.defaultdict(dict)
        for x in CON:
            if x['st']==st and not x['by'] and 1974<=x['y']<=(2023 if c in('S03','S09') else 2008) and x['dl']<(5 if c in('S03','S09') else 4):E[x['y'],x['a']].setdefault(x['no'],x['name'])
        for (y,a),L in sorted(E.items()):
            s=[sm(nm,L[no]) if nm else .7 for no,nm in A if no in L]
            if c=='S23' and len(L)==60:R={no:no for no,nm in A if no in L};how='number'
            elif len(s)>.85*min(len(A),len(L)) and np.mean(np.array(s)>.6)>.93 and len(L)>=.8*len(A):R={no:no for no,nm in A if no in L};how='number'
            elif c in('S26','S27','S23') and len(L)>50:      # what is left of the undivided state's list, paired by name
                from scipy.optimize import linear_sum_assignment
                rest=sorted(L.items())
                if c!='S23':T=align(sorted((int(no),nm) for s,no,nm in O if s==(dict(S26='S12',S27='S04')[c])),rest);rest=[l for l in rest if l[0] not in set(T.values())]
                if len(rest)>1.2*len(A):continue
                M=np.array([[sm(x[1],l[1]) for l in rest] for x in A]);i,j=linear_sum_assignment(-M);R={A[p][0]:rest[t][0] for p,t in zip(i,j) if M[p,t]>.6};how='pairs'
            else:R=align(A,sorted(L.items()));how='order'
            out[st,y,a]=R,how,len(L),[(no,nm,L[R[no]]) for no,nm in A if no in R and nm and sm(nm,L[R[no]])<.7]
    return c,len(A),out
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:R=p.map(job,sorted(fam,key=lambda c:c not in('S24','S12','S04','S26','S27','S23','S02')),chunksize=1)
    pickle.dump({c:o for c,_,o in R},open(B+'/out12/ali.pkl','wb'))
    for c,m,o in sorted(R):
        print(c,m,' '.join(f"{st[:3]}{y}{'n' if h=='number' else 'o'}:{len(r)}/{k}" for (st,y,a),(r,h,k,w) in o.items()));w={(x[1],x[2]) for v in o.values() for x in v[3]};print('    ',list(w)[:12])

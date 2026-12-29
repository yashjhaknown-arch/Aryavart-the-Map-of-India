import pickle,collections,json
D='work/au/tcpd_'
GE=pickle.load(open(D+'GE.pkl','rb'));AE=pickle.load(open(D+'AE.pkl','rb'))
# the years after that table: the results on the site, which name the first three; all the others together share what is left
_N=dict(br='Bihar',uk='Uttarakhand',kl='Kerala',mn='Manipur',mz='Mizoram',ml='Meghalaya',up='Uttar_Pradesh',gj='Gujarat',wb='West_Bengal',tn='Tamil_Nadu',ap='Andhra_Pradesh',ts='Telangana',ka='Karnataka',od='Odisha',mp='Madhya_Pradesh',rj='Rajasthan',cg='Chhattisgarh',jh='Jharkhand',hr='Haryana',pb='Punjab',hp='Himachal_Pradesh',dl='Delhi',mh='Maharashtra',sk='Sikkim',nl='Nagaland',tr='Tripura',ga='Goa',ar='Arunachal_Pradesh',jk='Jammu_&_Kashmir',py='Puducherry');_N['as']='Assam'
_H=set((k[0],k[1]) for k in AE)
for _i,_v in json.load(open('work/b14/acres.json')).items():
    _s,_n=_i.split('-')
    for r in sorted(_v[2],key=lambda r:-(r[2] or 0)):# a general election stands before a bye-election of the same year
        if r[0]>=2022 and _s in _N and (_N[_s],r[0]) not in _H and len(r[11])==3 and r[7]:
            t=[(c[0],c[1],c[2]) for c in r[11]];k=max(0,r[10]-3);AE[(_N[_s],r[0],int(_n),'0')]=t+[('Other candidates','OTH',max(1,round((r[7]-sum(c[2] for c in t))*.8/max(1,k))))]*k
# the table lacks the runner-up of Embalam 2011; name and votes from the office's own final result sheet (ceopuducherry.py.gov.in)
_k=('Puducherry',2011,21,'0')
if _k in AE and not any(c[1]=='INC' for c in AE[_k]):AE[_k]=sorted(list(AE[_k])+[('M. CANDASSAMY','INC',11465)],key=lambda c:-c[2])
_k=('Puducherry',2016,21,'0')
if _k in AE and not any(c[1]=='INC' for c in AE[_k]):AE[_k]=sorted(list(AE[_k])+[('CANDASSAMY, M.','INC',18945)],key=lambda c:-c[2])
if __name__=='__main__':
    for n,d in(('GE',GE),('AE',AE)):
        Y=collections.defaultdict(collections.Counter)
        for s,y,k,p in d:
            if p=='0' and y>=2004:Y[y][s]+=1
        for y in sorted(Y):print(n,y,sum(Y[y].values()),dict(Y[y]) if len(Y[y])<14 else len(Y[y]))

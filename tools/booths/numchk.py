import pickle,re,collections,sys
S='work/b14/'
def num(h):
    m=re.match(r'^\s*0*(\d{1,3})\s*([A-Za-z]?)\s*$',str(h) if h is not None else '');return int(m[1]) if m else None
# where the printed number and the number given to the booth differ, for every scanned set of this round
for k in sys.argv[1:]:
    try:P=pickle.load(open(S+f'par_{k}.pkl','rb'))
    except Exception as e:print(k,'-',type(e).__name__);continue
    o=[]
    for a,d in sorted(P.items()):
        if not d or not d.get('B'):continue
        B=d['B'];best=None
        for c in range(max((len(b['h']) for b in B),default=0)):
            L=[(num(b['h'][c]) if len(b['h'])>c else None) for b in B];n=sum(x is not None for x in L);Q=[q for q in L if q is not None]
            ris=sum(1 for x,y in zip(Q,Q[1:]) if 0<=y-x<=4)
            if n>.6*len(B) and ris>.8*n:
                diff=sum(1 for x,b in zip(L,B) if x is not None and b.get('ps') is not None and int(re.match(r'\D*(\d+)',str(b['ps']))[1])!=x)
                if best is None or diff<best[0]:best=(diff,c,n)
        if best and best[0]>max(6,.05*len(B)):o.append((a,len(B),best))
    print(k,len(P),'numbers differ from the printed ones:',o[:14])

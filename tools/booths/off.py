import pickle,collections,json
D='work/au/tcpd_'
GE=pickle.load(open(D+'GE.pkl','rb'));AE=pickle.load(open(D+'AE.pkl','rb'))
if __name__=='__main__':
    for n,d in(('GE',GE),('AE',AE)):
        Y=collections.defaultdict(collections.Counter)
        for s,y,k,p in d:
            if p=='0' and y>=2004:Y[y][s]+=1
        for y in sorted(Y):print(n,y,sum(Y[y].values()),dict(Y[y]) if len(Y[y])<14 else len(Y[y]))

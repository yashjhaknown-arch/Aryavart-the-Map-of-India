# every election of a seat side by side: how many booths each party led → b/h/<state>.json. run after ix2.py
import json,glob,re,gzip,os,collections,numpy as np
R='./';os.makedirs(R+'b/h',exist_ok=True);H=collections.defaultdict(lambda:collections.defaultdict(dict));PN=collections.defaultdict(dict)
for f in glob.glob(R+'b/i*.json'):
    y=re.search(r'/i(v?\d\d)\.json',f)[1]
    for st,d in json.load(open(f)).items():
        if st=='pic' or not d['d'] or d.get('t'):continue
        z=np.frombuffer(gzip.decompress(open(R+f'b/{st}{y}.bin','rb').read(d['d'])),np.uint8);n=len(z)//6;L=z[4*n:5*n];o=0;assert n==sum(e[3] for e in d['s']),(st,y)
        for e in d['s']:
            l=L[o:o+e[3]];o+=e[3]
            if not isinstance(e[0],int) or not e[0]:continue# old seats and parts without a seat number
            c=collections.Counter(l.tolist());q=[(d['p'][p] if p<len(d['p']) else ['',''],k) for p,k in c.most_common()];m=collections.Counter()
            for (co,na),k in q:
                key=co or ('' if na in('','Independent') else na)
                if co=='IND':key='IND'
                m[key]+=k;PN[st][key]=[co,'Independent' if co=='IND' else na]
            H[st][e[0]][y]=[e[3],m]
tot=0
for st,A in H.items():
    E=sorted({y for a in A.values() for y in a},key=lambda y:(-int(y.replace('v','')),y[0]=='v'));P=[];ix={}
    if len(E)<2:continue
    big={}# the parties that count in the whole state stay in every seat, so that the sums agree with the page of the state
    for y in E:
        m=collections.Counter();n=0
        for a in A.values():
            if y in a:m.update(a[y][1]);n+=a[y][0]
        big[y]={k for k,v in m.items() if v>=.005*n}
    S={}
    for a in sorted(A):
        r=[]
        for y in E:
            if y not in A[a]:continue
            n,m=A[a][y];w=[E.index(y),n];t=[(k,v) for k,v in m.most_common(12) if k and (v>=.015*n or k in big[y])]
            for k,v in t:
                if k not in ix:ix[k]=len(P);P.append(PN[st][k])
                w+=[ix[k],v]
            r.append(w)
        S[a]=r
    s=json.dumps(dict(e=E,p=P,s=S),ensure_ascii=False,separators=(',',':'));open(R+f'b/h/{st}.json','w').write(s);tot+=len(s)
print('history of',len(H),'states',tot//1000,'KB',{s:len(open(R+f'b/h/{s}.json').read())//1000 for s in('up','br','tn','ap') if os.path.exists(R+f'b/h/{s}.json')})

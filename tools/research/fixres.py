# corrections found by the check of all results (Dec 2026); every rule is listed here -> data/<state>.json, data/ls.json, fixed copies con_ac.pkl, con_pc.pkl
import sys,pickle,json,collections
R='./';sys.path.insert(0,R+'tools/shared');import pk
S=pickle.load(open('site.pkl','rb'));log=collections.Counter();touch=set()
P=json.load(open(R+'data/seats.json'))['objects'];NM={g['properties']['i']:g['properties']['n'] for k in('ac','pc') for g in P[k]['geometries']};print('wb-70',NM['wb-70'],'| pb-70',NM['pb-70'])
rec=lambda s,n:next(r for r in S[s] if r[0]==n)
ban=[e for e in next(r for r in S['ls-br'] if NM.get(f'br-ls-{r[0]}')=='Banka')[2] if e[0] in(2009,2010)];print('Banka',[(e[0],e[2],e[11][:2]) for e in ban]);print('Rejinagar',[(e[0],e[2],e[11][0]) for e in rec('wb',70)[2] if e[0]>2010])
print('one candidate:',[ (s,r[0],e) for s,L in S.items() for r in L for e in r[2] if len(e[11])==1][:4])
rej=bk=None
for s,L in S.items():
    for r in L:
        K=[]
        for e in r[2]:
            v=[q[2] for q in e[11]]
            if any('Unnamed' in q[0] for q in e[11]):log['no names']+=1;touch.add(s);continue
            if s=='br' and r[0]==27 and e[0]==2010 and e[2]:bk=e;log['Bajpatti']+=1;touch.add(s);continue
            if s=='pb' and r[0]==70 and e[0]==2013 and e[2]:rej=e;log['Jagraon']+=1;touch.add(s);continue
            if s=='tn' and r[0]==198 and e[0]==2019 and e[2] and e[11][0][0][:2]=='07':e[11]=e[11][1:];e[7]-=87079;e[9]=round(100*e[7]/e[8],1);e[10]-=1;log['Andipatti']+=1;touch.add(s)
            if min(v or [0])<0 or e[7]<0:
                e[7]=0;e[9]=0
                for q in e[11]:q[2]=max(0,q[2])
                log['votes not given']+=1;touch.add(s)
            if e[6]==1 and e[8] and (e[7]>e[8] or e[9]>100):e[8]=0;e[9]=0;log['electorate impossible']+=1;touch.add(s)
            K.append(e)
        r[2]=K
if rej and not any(e[0]==2013 and e[2] for e in rec('wb',70)[2]):
    rej[8]=0;rej[9]=0;L=rec('wb',70)[2];L.append(rej);L.sort(key=lambda e:(e[0],e[2]));touch.add('wb');log['to Rejinagar']+=1
bn=next(r for r in S['ls-br'] if NM.get(f'br-ls-{r[0]}')=='Banka')[2]
if bk and not any(e[0]==2010 for e in bn):bk[8]=0;bk[9]=0;bk[11][0][0]='Putul Kumari';bk[11][1][0]='Jai Prakash Narayan Yadav';bk[1]=11;bn.append(bk);bn.sort(key=lambda e:(e[0],e[2]));touch.add('ls-br');log['to Banka']+=1
print(dict(log),sorted(touch))
if len(sys.argv)>1:
    for s in touch:
        if not s.startswith('ls-'):pk.save(R+f'data/{s}.json',S[s])
    if any(s.startswith('ls-') for s in touch):
        o=pk.load(R+'data/ls.json')
        for s in touch:
            if s.startswith('ls-'):o[s[3:]]=S[s]
        pk.save(R+'data/ls.json',o)
    pickle.dump(S,open('site2.pkl','wb'))

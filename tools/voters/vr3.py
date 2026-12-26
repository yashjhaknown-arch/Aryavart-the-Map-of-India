# voter rolls by seat and district into data/rolls.json
import json,collections
exec(open('../tools/voters/vr1.py').read().split("if __name__")[0])
exec(open('../tools/voters/pp.py').read().split("if __name__")[0].replace("open('pop/rep.txt').read()","''"))
SD=json.load(open('seat_district.json'));ADULT=dict(jk=10475,hp=5851,pb=24152,uk=8822,hr=22552,dl=15529,rj=56611,up=161685,br=83027,wb=77030,jh=27791,od=34645,cg=21477,mp=60196,gj=53301,mh=98127,ap=41332,ka=51906,kl=27740,tn=60189,ts=29351);ADULT['as']=25889
S={};skip=[];nul=0
# seat counts printed with assembly results: used where no earlier roll by seat could be read
import pandas as pd
DD='./dl/';c_=['State_Name','Year','Constituency_No','Poll_No','Position','Electors']
a1=pd.read_csv(DD+'in-rolls__eci_results/data/release/AE_2023_2026.csv.gz',usecols=c_,low_memory=False);a2=pd.read_csv(DD+'tcpd__tcpd-ld-data-archive/downloads/All_States/All_States_AE.csv.gz',usecols=c_,low_memory=False)
AE={};AW=dict(mh='November 2024',hr='October 2024',jh='November 2024',jk='October 2024',tr='February 2023')
for c,n,y,q in[('mh','Maharashtra',2024,a1),('hr','Haryana',2024,a1),('jh','Jharkhand',2024,a1),('jk','Jammu_&_Kashmir',2024,a1),('tr','Tripura',2023,a2)]:
    x=q[(q.State_Name==n)&(q.Year==y)&(q.Poll_No==0)].drop_duplicates('Constituency_No');AE[c]={int(i):int(e) for i,e in zip(x.Constituency_No,x.Electors)};print(c,len(AE[c]),sum(AE[c].values()))
K=K+['ae']
for s in d['states']:
    c=C[s['code']];R={r['k']:r for r in s['rolls']}
    if c in('tr','jk'):R={}            # only a few seats have been read
    if c in AE:R['ae']={'ac':[[n,e,0,0,0,0,0] for n,e in AE[c].items()]}
    if c in('ap','rj'):R.pop('ge2024',None)               # parts are missing
    ks=[i for i,k in enumerate(K) if k in R];seats=sorted({a[0] for r in R.values() for a in r['ac']})
    X={K[i]:{a[0]:a[1:] for a in R[K[i]]['ac']} for i in ks};bk='ssr2025' if 'ssr2025' in X else 'ge2024' if 'ge2024' in X else 'ae' if 'ae' in X else None;nk=next(k for k in('ssr2027','sirfinal','sirdraft','ssr2025','ae') if k in X)
    if bk==nk:bk=None
    V=[];W=[];Y=[]
    for n in seats:
        row=[]
        for i in ks:
            q=X[K[i]].get(n);v=q[0] if q else 0
            if K[i]=='ge2024' and q and 'ssr2025' in X and n in X['ssr2025']:
                b=X['ssr2025'][n]
                if b[0]>1.08*v and b[5]>1.04*q[5]:v=0;nul+=1
            row.append(v)
        V+=row
        f=lambda k:(lambda q:(round(1000*q[1]/q[2]) if q and q[2] else 0,round(1000*q[4]/max(1,q[1]+q[2]+q[3])) if q else 0))(X[k].get(n)) if k else (0,0)
        a,b=f(bk),f(nk);W+=[a[0],b[0]];Y+=[a[1],b[1]]
    ids=[f'{c}-{n}' for n in seats];ds=[SD.get(i) for i in ids];D=sorted({x for x in ds if x})
    tot=lambda k:[sum(q[j] for q in X[k].values()) for j in(0,1,2,3,4)] if k else 0
    S[c]=dict(k=ks,n=seats if seats!=list(range(1,len(seats)+1)) else len(seats),v=V,w=W,y=Y,b=bk and K.index(bk),e=K.index(nk),T=[tot(bk),tot(nk)],D=[x.split('-',2)[2] for x in D],d=[D.index(x) if x else -1 for x in ds],yr=[(s.get('pipe') or {}).get(k,{}).get('year') for k in('sirdraft','sirfinal')])
    if c in AW:S[c]['ae']=AW[c]
    if c in('ch','ld','dn','an','la'):S[c]['u']=1
P2={c:[v[0],v[1],v[2],ADULT.get(c,0)] for c,v in P.items()}
# official totals: finals published on 22 and 23 December 2026, and the count of 12 May 2026 where no earlier roll was read
OF={'ap':[37745760,'22 December 2026'],'ts':[27035152,'22 December 2026'],'hr':[17442265,'23 December 2026'],'nl':[1223878,'22 December 2026']}
P2D='27 October 2025';P3D='12 May 2026'
BF={c:[n,P2D] for c,n in dict(an=310404,cg=21230737,ga=1185034,gj=50843436,kl=27850855,ld=57813,mp=57406143,py=1021578,rj=54656215,tn=64114587,up=154430092,wb=76637529).items()}
BF.update({c:[n,P3D] for c,n in dict(ap=41616061,ar=887607,ch=518663,dn=427849,hr=20663155,jh=26489777,ka=55574064,mh=98664413,mn=2091999,ml=2343252,mz=875004,nl=1356858,dl=14823234,od=33433659,pb=21456297,sk=471094,tr=2897674,ts=33920705,uk=7976466).items()});BF['br']=[78969844,'24 June 2025']
# when the final roll is due, where only a draft is out, and where the check has not begun
FD={'mh':'2027-02-01','dl':'2027-02-01','jh':'2026-12-29','tr':'2027-04-07'};NS=['hp','jk','la']
o=dict(built=d['built'][:10],s=S,p=P2,india=[1425908,732075,693833,1016567],of=OF,bf=BF,fd=FD,ns=NS)
json.dump(o,open('./site/data/rolls.json','w'),separators=(',',':'))
import os;print(os.path.getsize('./site/data/rolls.json'),'bytes; skipped',skip,'2024 values dropped',nul,'seats',sum(len(x['d']) for x in S.values()))
b=[(c,x) for c,x in S.items() if x['b'] is not None]
print('states with before and SIR',len(b),'before',sum(x['T'][0][0] for c,x in b)/1e7,'now',sum(x['T'][1][0] for c,x in b)/1e7)
for c,x in S.items():
    if P2[c][3]:print(c,'now',x['T'][1][0],'per 100 adults %.1f'%(x['T'][1][0]/P2[c][3]/10),'before %.1f'%(x['T'][0][0]/P2[c][3]/10) if x['T'][0] else '')

Q={}
for c,x in S.items():
    B=BF[c][0] if c in BF else (x['T'][0][0] if x['T'][0] else 0);dk=2 if 2 in x['k'] else None
    dr=sum(x['v'][x['k'].index(2)::len(x['k'])]) if dk else 0;N=OF[c][0] if c in OF else x['T'][1][0]
    if B and dr:Q[c]=(B,dr,N)
print(len(Q),'states and territories: before %.2f draft %.2f newest %.2f crore'%tuple(sum(q[i] for q in Q.values())/1e7 for i in range(3)))
print({c:round(100*(1-q[2]/q[0]),1) for c,q in Q.items()})

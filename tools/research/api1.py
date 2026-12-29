# open data files: results of every seat since 1952 with lasting seat IDs -> api/v1/
import pickle,json,csv,os,re,collections,sys
from rapidfuzz import fuzz
R='./';O=R+'api/v1/';os.makedirs(O+'assembly-results',exist_ok=True);sys.path.insert(0,R+'tools/shared');import pk
exec(open('code/trend3.py').read().split("A,G=")[0]);S=pickle.load(open('site2.pkl','rb'));con=pickle.load(open('../out12/con12.pkl','rb'));conp=pickle.load(open('../out/conp.pkl','rb'))
SN={v:k.replace('_',' ') for k,v in CD.items()};SN.update(ga='Goa',dl='Delhi',py='Puducherry',od='Odisha',uk='Uttarakhand',jk='Jammu and Kashmir',an='Andaman and Nicobar Islands',ld='Lakshadweep',ch='Chandigarh',dn='Dadra and Nagar Haveli and Daman and Diu',up='Uttar Pradesh',DNH='Dadra and Nagar Haveli',DD='Daman and Diu',la='Ladakh',ts='Telangana')
CD.update({'Dadra and Nagar Haveli and Daman and Diu':'dn','Andaman and Nicobar':'an','Goa Daman and Diu':'ga','Dadra and Nagar Haveli And Daman and Diu':'dn'})
J=json.load(open(R+'data/seats.json'))['objects'];ac={g['properties']['i']:g['properties'] for g in J['ac']['geometries']};pc={g['properties']['i']:g['properties'] for g in J['pc']['geometries']}
def clean(x,lv):
    v=[q[2] for q in x['c']]
    if any('Unnamed' in q[0] for q in x['c']):return None
    if lv=='ac' and x['st']=='Bihar' and x['no']==27 and x['y']==2010 and x['by']:return None
    if lv=='ac' and x['st']=='Punjab' and x['no']==70 and x['y']==2013 and x['by']:x=dict(x,st='West_Bengal',name='Rejinagar',dl=4);
    if x['c'][0][0][:5]=='07/03':x=dict(x,c=x['c'][1:],vv=x['vv']-87079,n=x['n']-1,to=0)
    x=dict(x,c=[[a,b,max(0,c)] for a,b,c in x['c']],vv=max(0,x['vv']))
    if x['s']==1 and x['el'] and (x['vv']>x['el'] or x['to']>100):x['el']=0;x['to']=0
    return x
W=json.load(open('periods.json')) if 0 else {}
PER={}
def build(L,lv):
    L=[y for y in (clean(x,lv) for x in L) if y]
    if lv=='pc':L.append({'st':'Bihar','y':2010,'m':11,'by':1,'no':27,'dl':4,'name':'Banka','ty':'GEN','s':1,'c':[['Putul Kumari','IND',288958],['Jai Prakash Narayan Yadav','RJD',219839],['I. R. S. Saini','BSP',57702]],'vv':664535,'el':0,'to':0,'n':7})
    # a set of seats is known by the first general election held on it; a new set starts with new borders or new numbers
    nz=lambda s:re.sub('[^a-z]','',re.sub(r'\(.*?\)','',s.lower()));G=collections.defaultdict(lambda:collections.defaultdict(dict));D={}
    for x in L:
        if not x['by']:G[x['st']][x['y']][x['no']]=nz(x['name']);D[x['st'],x['y']]=x['dl']
    F=collections.defaultdict(list)
    for st,Y in G.items():
        last=None
        for y in sorted(Y):
            new=last is None or D[st,y]!=D[st,last] or y<1960
            if not new:
                k=[n for n in Y[y] if n in Y[last]];new=sum(fuzz.ratio(Y[y][n],Y[last][n])>=60 for n in k)<.5*len(k)
            if new:F[st].append(y)
            last=y
    out=[]
    for x in L:
        ys=F.get(x['st']) or [x['y']];f=([y for y in ys if y<=x['y']] or ys[:1])[-1];c=code(x['st'])
        if c is None:print('no code',x['st']);continue
        x['f']=f;x['sc']=c;x['id']=f"{lv.upper()}-{c.upper()}-{f}-{x['no']:03d}";out.append(x)
    PER[lv]={code(k):v for k,v in F.items()}
    return out
A=build(con,'ac');P=build(conp,'pc')
# what the site shows goes first: names and figures corrected there; and which seats of today carry on an older one
key=lambda y,m,by,vv,el:(y,by,vv,el);IX=collections.defaultdict(list)
for x in A:IX['a',x['sc'] if x['sc'].islower() else '',key(x['y'],x['m'],x['by'],x['vv'],x['el'])].append(x);
IA=collections.defaultdict(list)
for lv,L in(('ac',A),('pc',P)):
    for x in L:IA[lv,x['y'],x['by'],x['vv'],x['el']].append(x)
LK=collections.defaultdict(dict);fix=0;miss=0
for s,Ls in S.items():
    lv='pc' if s.startswith('ls-') else 'ac';st=s[-2:]
    for r in Ls:
        me=f'{st}-ls-{r[0]}' if lv=='pc' else f'{st}-{r[0]}'
        for e in r[2]:
            c=[x for x in IA.get((lv,e[0],e[2],e[7],e[8]),[])]
            if len(c)>1:c=[x for x in c if [q[2] for q in x['c'][:2]]==[q[2] for q in e[11][:2]]] or c
            if not c:miss+=1;continue
            x=c[0];LK[x['id']].setdefault(me,'same seat' if e[3]==0 else 'by area' if e[3]==1 else 'by name')
            if x['c']!=e[11]:x['c']=e[11];fix+=1
print('site rows without a match',miss,'names or votes taken from the site',fix,'IDs linked',len(LK))
ld=lambda x:'TCPD 1951-62' if x['y']<1963 else 'in-rolls (ECI)' if x['y']>2023 or x['by'] and x['y']>2021 or x['y']==2023 and x['sc'] in('mp','rj','cg','ts','mz') else 'Lok Dhaba (ECI)'
H='seat_id,state_code,state,year,month,by_election,seat_no,seat_name,reserved_for,seats_in_constituency,registered_voters,valid_votes,turnout_pct,candidates,winner,winner_party,winner_votes,second,second_party,second_votes,third,third_party,third_votes,margin_votes,margin_pct,source,confidence'.split(',')
def row(x):
    c=x['c'];s=x['s'];g=lambda i:list(c[i]) if i<len(c) else ['','',''];m=c[s-1][2]-c[s][2] if len(c)>s and c[s][2] else ''
    con='official' if x['el'] and x['vv'] and x['m'] else 'official, a figure or the month is missing'
    return [x['id'],x['sc'],SN[x['sc']],x['y'],x['m'] or '',x['by'],x['no'],x['name'],{'GEN':'','SC':'Scheduled Castes','ST':'Scheduled Tribes'}.get(x['ty'],x['ty']),s,x['el'] or '',x['vv'] or '',x['to'] or '',x['n'],*g(0),*g(1),*g(2),m,round(100*m/x['vv'],2) if m!='' and x['vv'] else '',ld(x),con]
def wr(f,h,rows):
    with open(O+f,'w',newline='',encoding='utf-8') as fh:w=csv.writer(fh,lineterminator='\n');w.writerow(h);w.writerows(rows)
    return len(rows),os.path.getsize(O+f)
P.sort(key=lambda x:(x['sc'],x['y'],x['m'],x['by'],x['no']));print(PER);print('ls',wr('lok-sabha-results.csv',H,[row(x) for x in P]))
by=collections.defaultdict(list)
for x in A:by[x['sc']].append(x)
tot=[wr(f'assembly-results/{s.lower() if s.islower() else SN[s].lower().replace(" ","-")+"-until-1956" if s not in("MD","MY") else {"MD":"madras-until-1968","MY":"mysore-until-1973"}[s]}.csv',H,[row(x) for x in sorted(L,key=lambda x:(x['y'],x['m'],x['by'],x['no']))]) for s,L in by.items()];print('ac',len(tot),sum(t[0] for t in tot),round(sum(t[1] for t in tot)/1e6,1),'MB')
# lasting IDs
HH='seat_id,level,state_code,state,first_election,last_election,seat_no,seat_name,other_spellings,reserved_for,elections,seats_today,link'.split(',');hs=[]
for lv,L in(('ac',A),('pc',P)):
    g=collections.defaultdict(list)
    for x in L:g[x['id']].append(x)
    for i,X in g.items():
        n=collections.Counter(x['name'] for x in X).most_common();l=LK.get(i,{});k=set(l.values());hs.append([i,'assembly' if lv=='ac' else 'Lok Sabha',X[0]['sc'],SN[X[0]['sc']],min(x['y'] for x in X),max(x['y'] for x in X),X[0]['no'],n[0][0],'; '.join(a for a,_ in n[1:]),{'GEN':'','SC':'Scheduled Castes','ST':'Scheduled Tribes'}.get(X[-1]['ty'],''),len(X),' '.join(sorted(l,key=lambda s:int(s.split('-')[-1]))),'same seat' if 'same seat' in k else 'by area' if 'by area' in k else 'by name' if k else 'none found'])
hs.sort(key=lambda r:(r[1],r[2],int(r[0].split('-')[2]),r[6]));print('ids',wr('constituencies-historical.csv',HH,hs),collections.Counter((r[1],r[12]) for r in hs))
pickle.dump((A,P,hs,dict(LK)),open('api1.pkl','wb'));print(hs[5],hs[-3]);print([r for r in hs if r[0].startswith('AC-UP-1974-')][:2])

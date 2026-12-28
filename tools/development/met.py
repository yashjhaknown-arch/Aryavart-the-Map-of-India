# metro stations of the open map: duplicates joined, open or being built, district; and the newest tap and Jan Dhan figures -> data/metro.json, data/now.json
# met.py stations.pkl chennai.txt site/data/local.json jandhan.html     (local.json unpacked, see README)
import pickle,json,re,math,sys,collections,html
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
st0,chen,dist,jd=sys.argv[1:5]
W=pickle.load(open(st0,'rb'))[1];L=json.load(open('data/devl.json'));D=json.load(open('data/dev.json'));K=list(D['d'])
def dec(s,q):
    j=x=y=0;a=[]
    def v():
        nonlocal j
        r=h=0
        while 1:
            b=ord(s[j])-63;j+=1;r|=(b&31)<<h;h+=5
            if b<32:return ~(r>>1) if r&1 else r>>1
    while j<len(s):x+=v();y+=v();a.append((x/q,y/q))
    return a
T={}
for k in('mt','rb'):T[k]=STRtree([LineString(p) for o in L[k] for i in range(1,len(o),2) if len(p:=dec(o[i+1],1e4))>1])
near=lambda k,x,y:T[k].geometries[T[k].nearest(Point(x,y))].distance(Point(x,y))*108
from topo import feats
F=list(feats(dist));S=STRtree([g for _,g in F])
def dis(x,y):
    p=Point(x,y)
    for i in S.query(p):
        if F[i][1].contains(p):return F[i][0]['i']
    return F[S.nearest(p)][0]['i']
TA={'நந்தனம்':'Nandanam','ஏ ஜி டி.எம்.எஸ்':'AG–DMS','சின்னமலை':'Little Mount','தேனாம்பேட்டை':'Teynampet','சைதாப்பேட்டை':'Saidapet','ஆயிரம் விளக்கு':'Thousand Lights','எல் ஐ சி':'LIC','அரசினர் தோட்டம்':'Government Estate','கிண்டி':'Guindy','சுங்கச்சாவடி':'Tollgate','புது வண்ணாரப்பேட்டை':'New Washermanpet','மீனம்பாக்கம்':'Meenambakkam','வண்ணாரப்பேட்டை':'Washermanpet','சென்னை விமான நிலையம்':'Chennai International Airport','சென்னை விமான நிலையம்':'Chennai International Airport','नागपुर रेल्वे स्टेशन':'Nagpur Railway Station','Subway to CTC Bus Stand and Road Crossing':'Mahanayak Uttam Kumar'}
LINE=r'\s*[\[(]([A-Z][a-z]+ Line|Line \d+\w?)[\])]'
def clean(n):
    if not n:return'',''
    n=TA.get(n,n).split(';')[0];l=re.search(LINE,n);n=re.sub(LINE,'',n);n=re.sub(r'\(u/c\)|\(\s*[A-Z]{3,5}\s*\)$','',n);n=re.sub(r'[^ -~–’]+','',n);n=re.sub(r'(\s+Metro Station|\s+Metro|(?<!Railway)(?<!Bus)\s+Station)$','',n.strip()).strip()
    return re.sub(r'\s+',' ',n),l[1] if l else''
key=lambda n:re.sub(r'(east|west)$|[^a-z0-9]','',n.lower())
t=open(chen,encoding='utf-8').read();t=re.sub(r'<ref[^>]*/>|<ref.*?</ref>','',t,flags=re.S);o0=t.index('=== Operational');o1=t.index('Under-construction');norm=lambda s:re.sub(r'(junction|busterminus|central|road|metro)|[^a-z]','',s.lower())
OP={norm(re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]|\{\{metro\|([^}]*)\}\}',lambda m:m[1] or m[2],r)) for r in re.findall(r'^\|[^\n]*?\|\s*((?:\[\[|\{\{metro)[^\n]*)',t[o0:o1],flags=re.M)};print('Chennai open list',len(OP))
A=[]
for x,y,n,g in W:
    nw=g.get('network','')
    if not(68<x<97.5 and 6.5<y<36) or re.search('Lahore|Dhaka|لاہور|Saddar',nw) or nw=='MRT' or g.get('station') in('monorail','light_rail') or n in('Madhavaram Depot','Chennai Suburban Terminal (Moore Market Complex)'):continue
    a,b=near('mt',x,y),near('rb',x,y)
    if min(a,b)>1.2:continue
    c=any(k.startswith('constr') or k=='proposed' for k in g);s=1 if c else 0 if a<=.35 else 1 if b<=.35 else 0 if a<=b else 1
    nm,l=clean(n);A.append([x,y,nm,s,l,nw,g.get('operator',''),g.get('start_date',''),0])
A.sort(key=lambda o:(o[3],-len(o[2])>=0,-len(o[7])));M=[]
for o in A:
    for m in M:
        d=math.hypot((m[0]-o[0])*math.cos(math.radians(o[1])),m[1]-o[1])*111
        if d<.12 or d<.65 and key(m[2])==key(o[2])!='':
            if o[4] and o[4]!=m[4] and m[4]:m[8]=1
            if not m[2]:m[2]=o[2]
            break
    else:M.append(o)
def city(d,nw,op):
    s=nw+' '+op
    if d.startswith(('d-dl','d-hr','d-up-gau','d-up-gha','d-up-mee')):
        return 'Delhi–Meerut rapid rail' if re.search('RapidX|RRTS|Namo|NCRTC',nw) else 'Meerut metro' if 'Meerut' in nw else 'Noida metro' if 'Noida' in s else 'Gurugram metro' if 'Gurg' in s or 'Rapid Metro' in s else 'Delhi metro'
    P={'d-gj-surat':'Surat metro','d-gj':'Ahmedabad metro','d-ka':'Bengaluru metro (Namma Metro)','d-kl':'Kochi metro','d-mh-nagpur':'Nagpur metro','d-mh-pune':'Pune metro','d-mh-raigad':'Navi Mumbai metro','d-mh':'Mumbai metro','d-mp-bhopal':'Bhopal metro (Bhoj Metro)','d-mp':'Indore metro','d-rj':'Jaipur metro','d-tn':'Chennai metro','d-ts':'Hyderabad metro','d-up-agra':'Agra metro','d-up-kanpur':'Kanpur metro','d-up-lucknow':'Lucknow metro','d-wb':'Kolkata metro','d-br':'Patna metro'}
    return next((P[k] for k in sorted(P,key=len,reverse=True) if d.startswith(k)),'')
out=[];lost=0;ns=[];OKC={'Alandur','St. Thomas Mount','CMBT','Central','Thiruvottriyur','Thiruvottiyur Theradi'}  # open, but written another way in the list
for x,y,n,s,l,nw,op,sd,two in M:
    d=dis(x,y);c=city(d,nw,op)
    if c=='Chennai metro' and not s and norm(n) not in OP and n not in OKC:ns.append(n);s=1
    if not n or not c:lost+=1;continue
    out.append([n,round(x,4),round(y,4),s,c,d,two])
C=sorted({o[4] for o in out});ds=sorted({o[5] for o in out});out.sort(key=lambda o:(C.index(o[4]),o[3],o[0]))
print(len(A),len(M),len(out),'without a name left out',lost,'| set to being built in Chennai:',ns)
R=collections.defaultdict(lambda:[0,0])
for o in out:R[o[4]][o[3]]+=1
print(dict(R));print('open',sum(o[3]==0 for o in out),'being built',sum(o[3]==1 for o in out))
json.dump({'c':C,'d':ds,'s':[[o[0],o[1],o[2],o[3],C.index(o[4]),ds.index(o[5]),*([1] if o[6] else [])] for o in out]},open('data/metro.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
# Jan Dhan by state
h=open(jd,encoding='utf-8',errors='ignore').read();N=json.load(open('data/now.json'));rows=[[html.unescape(re.sub(r'<[^>]+>','',c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>',r,flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>',h,flags=re.S)]
nb={v:k for k,v in N['jd']['v'].items()};J={};z=lambda s:float(s.replace(',',''))
for r in rows:
    if len(r)==7 and r[0].isdigit() and int(z(r[4])) in nb:J[nb[int(z(r[4]))]]=[int(z(r[4])),int(z(r[2])),round(z(r[5]),2),int(z(r[6]))]
print('Jan Dhan rows',len(J),set(N['jd']['v'])-set(J),J['in'],round(sum(v[2] for k,v in J.items() if k!='in'),1));N['jd']['x']={k:v[1:] for k,v in J.items()}
# homes with an account in the village survey of 2020, by district: published nowhere newer
c=json.load(open('c/in.json'));N['jd']['h']={k:v for k,v in zip(c['i'],c['v']['+jd']) if k[:2]=='d-' and v is not None and v>=0};print('2020 by district',len(N['jd']['h']))
json.dump(N,open('data/now.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))

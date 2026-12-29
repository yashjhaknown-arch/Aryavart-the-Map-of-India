# people by district -> data/life.json
import json,re,sys,csv,collections
sys.path.insert(0,'tools/people')
import dm,lf1
B=dm.B;W=dm.W;OUR=dm.OUR;f=lf1.f
# districts formed after the survey carry the figure of the district they came out of
PAR={'d-as-bajali':'d-as-barpeta','d-mp-niwari':'d-mp-tikamgarh','d-ka-vijayanagar':'d-ka-ballari','d-ap-alluri-sitharama-raju':'d-ap-visakhapatnam','d-ap-tirupati':'d-ap-chittoor','d-ap-parvathipuram-manyam':'d-ap-vizianagaram','d-ap-anakapalli':'d-ap-visakhapatnam','d-ap-eluru':'d-ap-west-godavari','d-ap-annamayya':'d-ap-ysr-kadapa','d-ap-nandyal':'d-ap-kurnool','d-ap-sri-sathya-sai':'d-ap-anantapur','d-ap-kakinada':'d-ap-east-godavari','d-ap-palnadu':'d-ap-guntur','d-ap-dr-b-r-ambedkar-konaseema':'d-ap-east-godavari','d-ap-ntr':'d-ap-krishna','d-ap-bapatla':'d-ap-guntur','d-pb-malerkotla':'d-pb-sangrur','d-ml-eastern-west-khasi-hills':'d-ml-west-khasi-hills','d-mz-khawzawl':'d-mz-champhai','d-mz-saitual':'d-mz-aizawl','d-mz-hnahthial':'d-mz-lunglei','d-nl-noklak':'d-nl-tuensang','d-tn-chengalpattu':'d-tn-kancheepuram','d-tn-kallakurichi':'d-tn-viluppuram','d-tn-ranipet':'d-tn-vellore','d-tn-tirupathur':'d-tn-vellore','d-tn-mayiladuthurai':'d-tn-nagapattinam','d-tn-tenkasi':'d-tn-tirunelveli','d-ts-mulugu':'d-ts-jayashankar-bhupalpally','d-ts-narayanpet':'d-ts-mahabubnagar','d-ar-kamle':'d-ar-lower-subansiri','d-ar-shi-yomi':'d-ar-west-siang','d-ar-lower-siang':'d-ar-west-siang','d-ar-pakke-kessang':'d-ar-east-kameng','d-ar-lepa-rada':'d-ar-west-siang','d-cg-gaurela-pendra-marwahi':'d-cg-bilaspur','d-mn-kangpokpi':'d-mn-senapati','d-mn-tengnoupal':'d-mn-chandel','d-mn-kamjong':'d-mn-ukhrul','d-mn-pherzawl':'d-mn-churachandpur','d-mn-jiribam':'d-mn-imphal-east','d-mn-noney':'d-mn-tamenglong','d-mn-kakching':'d-mn-thoubal','d-wb-jhargram':'d-wb-paschim-medinipur','d-wb-alipurduar':'d-wb-jalpaiguri','d-wb-kalimpong':'d-wb-darjeeling'}
assert not [x for q in PAR.items() for x in q if x not in OUR],[x for q in PAR.items() for x in q if x not in OUR]
D={i:{} for i in OUR}
# 1. poverty: share of people counted as poor in several ways at once, 2015-16 and 2019-21
M=json.load(open(B+'mpi.json'));L=[];V={}
for s,R in M.items():
    c=dm.st(s.replace('Headcount Ratio Headcount Ratio ','').replace('District ','').replace('Dadra & Nagar Haveli & Daman & Diu','dnhanddd'))
    for j,r in enumerate(R):
        n=r[0]
        if c=='br':n=re.sub(r'\s*Metropolitan\s*|Morigaon\s*','',n)
        if c=='wb' and not n:n='Paschim Medinipur' if R[j-1][0]=='Paschim Bardhaman' else 'Purba Medinipur'
        r[0]=n=n or {'cg':'Uttar Bastar Kanker','jh':'Purbi Singhbum','an':'North & Middle Andaman'}[c];L.append((c,n));V[c,n]=(f(r[4]),f(r[1]))
X=dm.match(L,lf1.OV,0)
for a,i in X.items():
    if i:D[i]['pv'],D[i]['pv0']=V[a]
a,b=V['mh','Mumbai'],V['mh','Mumbai Suburban'];mix=lambda x,y:None if x is None or y is None else round((x*3085411+y*9356962)/12442373,2)   # one district on this map: weighted by the people of 2011
D['d-mh-mumbai']['pv']=mix(a[0],b[0]);D['d-mh-mumbai']['pv0']=mix(a[1],b[1])
# 2. the family health survey of 2023-24, with the value of 2019-21
KEY={'w10':12,'m10':13,'sch':9,'pre':11,'wn':14,'mn':15,'wp':88,'ib':35,'fv':44,'st':68,'uw':71,'ins':7,'bs':77,'bp':83,'cm':16,'ba':87,'hl':10,'tm':19,'tob':91,'alc':93};two={'w10','m10','sch','wn','mn','wp','ib','st','uw','cm','ba','tm','bs','bp','pre','hl'}
S=list(csv.DictReader(open(B+'nfhs6d/data/all_india_nfhs6_district.csv')));NO={}
chk={'w10':'women with 10','m10':'men with 10','sch':'female population','pre':'children age 2-4','wn':'women who have ever','mn':'men who have ever','wp':'women having a mobile','ib':'institutional births (','fv':'children age 12-23 months fully','st':'children under 5 years who are stunted','uw':'children under 5 years who are underweight','ins':'households with any usual member covered','bs':'blood sugar level - high or very high','bp':'elevated blood pressure','cm':'women age 20-24','ba':'women having a bank','hl':'households with any usual female','tm':'women age 15-19','tob':'men age 15 years and above who use','alc':'men age 15 years and above who consume'}
for r in S:   # by the words of each line: the sheets of some small territories number them differently
    t=re.sub(r'\s+',' ',r['indicator'].lower());a=(dm.st(r['state']),r['district'])
    for k,w in chk.items():
        if t.startswith(w) and (*a,k) not in NO:NO[(*a,k)]=(f(r['nfhs6_value']),f(r['nfhs5_value']),r['small_sample_flag']=='True')
N=sorted({(a,b) for a,b,_ in NO});X=dm.match(N,lf1.OV,0)
def take(a):
    o={}
    for k in KEY:
        v=NO.get((*a,k))
        if not v:print('no line',a,k);continue
        o[k]=v[0]
        if k in two:o[k+'0']=v[1]
    return o
for a,i in X.items():
    if i:D[i].update(take(a))
a,b=take(('mh','Mumbai')),take(('mh','Mumbai Suburban'));D['d-mh-mumbai'].update({k:(None if mix(a.get(k),b.get(k)) is None else round(mix(a[k],b[k]),1)) for k in a})
for i in('d-dn-daman','d-dn-diu'):D[i].update({k:v for k,v in D['d-dn-dadra-and-nagar-haveli'].items() if k[:2]!='pv'})
Q={}   # whose figure a newer district carries: p poverty, h health survey
for i,p in PAR.items():
    for g,ks in(('p',['pv','pv0']),('h',[k for k in D[p] if k[:2]!='pv'])):
        if D[i].get(ks[0] if g=='p' else 'w10') is None and any(D[p].get(k) is not None for k in ks):
            for k in ks:D[i][k]=D[p].get(k)
            Q.setdefault(i,[p,''])[1]+=g
json.dump(D,open(B+'people.json','w'))
cols=['pv','pv0']+[c for k in KEY for c in([k,k+'0'] if k in two else [k])]
print(len(cols),cols);n={c:sum(D[i].get(c) is not None for i in OUR) for c in cols};print(n);print({i:D[i] for i in('d-up-lucknow','d-mh-mumbai','d-ap-ntr')});print('nothing:',[i for i in OUR if D[i].get('w10') is None][:30])
print(len(Q),Q)
json.dump(Q,open(B+'peopleq.json','w'))
sm=collections.Counter(k for (a,b,k),v in NO.items() if v[2]);print('small samples',sm)

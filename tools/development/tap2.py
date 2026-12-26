# the districts that could not be joined by name, by hand; result into data/now.json
import json,pickle,collections
H,left=pickle.load(open('out/tap.pkl','rb'));f=lambda n:{x['KeyValue']:x for x in json.load(open(f'dl6/st-BindDistrictMap-{n}.json'))['d']}
A,B,S=f('0-1'),f('1-1'),f('0-0')
M={'816':'as-baksa','853':'hr-hisar','820':'nl-tuensang','817':'nl-kohima','819':'nl-dimapur','818':'nl-dimapur','835':'rj-barmer','834':'rj-ajmer','827':'rj-bharatpur','828':'rj-nagaur','830':'rj-alwar','842':'rj-jaipur','832':'rj-jodhpur','837':'rj-udaipur','801':'sk-gangtok','802':'sk-gyalshing','821':'cg-rajnandgaon','823':'cg-rajnandgaon','825':'cg-raigarh','824':'cg-janjgir-champa','822':'cg-koriya'}
assert {x[0] for x in left}==set(M);D=collections.defaultdict(list)
for i,v in H:D[i]+=v
for c,i in M.items():assert 'd-'+i in D,i;D['d-'+i].append(c)
o={i:[sum(int(A[c]['Total']) for c in v),sum(int(A[c]['Value']) for c in v),sum(int(B[c]['Value']) for c in v)] for i,v in D.items()}
N={'A & N Islands':'an','DNH and DD':'dn','D & NH and D & D':'dn'}
st=collections.defaultdict(lambda:[0,0,0])
for i,v in o.items():
    for j in range(3):st[i[2:4]][j]+=v[j]
T={(int(x['Total']),int(x['Value'])):x['Name'] for x in S.values()}
for s,v in sorted(st.items()):print(s,T.get((v[0],v[1]),'?????'),round(100*v[2]/v[0]),round(100*v[1]/v[0]),end=' | ')
assert all((v[0],v[1]) in T for v in st.values()) and len(st)==len(T)
bad=[i for i,v in o.items() if not v[0] or v[1]>v[0] or v[2]>v[1]];print('\nodd',[(i,o[i]) for i in bad])
J=json.load(open('./site/data/now.json'));tw={'in':[sum(v[j] for v in st.values()) for j in range(3)]};tw.update({'s-'+s:v for s,v in st.items()});tw.update(o)
J['tw']={'d':'24 December 2026','v':tw};json.dump(J,open('./site/data/now.json','w'),separators=(',',':'));print(tw['in'],len(tw))

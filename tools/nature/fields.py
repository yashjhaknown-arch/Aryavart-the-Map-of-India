# what the fields grow: data/fields.json (figures) and data/fields.bin (one dot = 5,000 hectares of one crop, on the farmland of its district)
import json,math,pickle,collections,re,numpy as np,pandas as pd
B='work/';R='./';UNIT=5000;rng=np.random.default_rng(7)
V=pd.read_pickle(B+'fields/vil.pkl');ids,geo=pickle.load(open(B+'fields/dis.pkl','rb'));DM=json.load(open(B+'lang/dm.json'))
AL={'293':'as-sribhumi','618':'as-kamrup-metropolitan','200':'br-kaimur','211':'br-west-champaran','213':'br-east-champaran','376':'cg-dantewada','381':'cg-kanker','384':'cg-koriya','644':'cg-baloda-bazar','649':'cg-balrampur','449':'gj-kutch','451':'gj-mehsana','631':'ka-ramanagara','009':'la-leh','409':'mp-narmadapuram','466':'mh-ahilyanagar','488':'mh-dharashiv','344':'od-angul','346':'od-balasore','347':'od-bargarh','350':'od-cuttack','351':'od-deogarh','373':'od-sundargarh','608':'pb-sahibzada-ajit-singh-nagar','225':'sk-gangtok','226':'sk-mangan','227':'sk-namchi','228':'sk-gyalshing','159':'up-lakhimpur-kheri'}
NEW={'759':['cg-rajnandgaon'],'760':['cg-koriya'],'761':['cg-rajnandgaon'],'762':['cg-janjgir-champa'],'763':[('cg-raigarh',['sarangarh','baramkela']),('cg-baloda-bazar',['bilaigarh'])],'766':['mp-rewa'],'784':['mp-satna'],'785':['mp-chhindwara'],'757':['nl-kohima'],'758':['nl-dimapur'],'764':['nl-dimapur'],'765':['nl-tuensang'],'767':['rj-bharatpur'],'768':['rj-nagaur'],'770':['rj-alwar'],'772':['rj-jodhpur'],'774':[('rj-ajmer',['beawar','masuda']),('rj-pali',['jaitaran','raipur'])],'775':['rj-barmer'],'777':['rj-udaipur'],'782':[('rj-jaipur',['kotputli','viratnagar']),('rj-alwar',['behror','bansur'])],'741':['sk-gangtok'],'742':['sk-gyalshing']}
CH={'mn-jiribam':'mn-imphal-east','mn-kakching':'mn-thoubal','mn-kamjong':'mn-ukhrul','mn-kangpokpi':'mn-senapati','mn-noney':'mn-tamenglong','mn-pherzawl':'mn-churachandpur','mn-tengnoupal':'mn-chandel','as-bajali':'as-barpeta'}
sdn=(V.subdistrict_name.fillna('')+' '+V.sdtname.fillna('')).str.lower();part={};ID=set(ids)
for c,L in NEW.items():
    if isinstance(L[0],str):part[c]=[('d-'+L[0],1.)]
    else:
        s=[V.sown[(V.d=='d-'+d)&sdn.apply(lambda x:any(t in x for t in T))].sum() for d,T in L];print(c,[(d,round(q)) for (d,_),q in zip(L,s)]);part[c]=[('d-'+d,q/sum(s)) for (d,_),q in zip(L,s)]
a=pd.read_csv(B+'lang/upag.csv',low_memory=False,dtype={'district_code':str});a=a[a.area.notna()&(a.area>0)]
def to(r):
    c=r.district_code
    if r.district_name=='Nayagada':return[('d-od-nayagarh',1.)]
    if r.district_name=='Yanam':return[('d-py-yanam',1.)]
    if c in part:return part[c]
    if c in AL:return[('d-'+AL[c],1.)]
    return[(DM[c],1.)] if c in DM else None
CR=[('rice','Rice',0,['Rice']),('wheat','Wheat',1,['Wheat']),('barley','Barley',1,['Barley']),('maize','Maize',2,['Maize']),('bajra','Bajra',2,['Bajra']),('jowar','Jowar',2,['Jowar']),('ragi','Ragi',2,['Ragi']),('millets','Small millets',2,['Small Millets']),
 ('gram','Gram',3,['Gram']),('tur','Tur',3,['Tur']),('moong','Moong',3,['Moong']),('urad','Urad',3,['Urad']),('lentil','Lentil',3,['Lentil']),('pulses','Other pulses',3,['Other Pulses']),
 ('soybean','Soybean',4,['Soybean']),('mustard','Mustard',4,['Rapeseed & Mustard']),('groundnut','Groundnut',4,['Groundnut']),('sesame','Sesame',4,['Sesamum']),('castor','Castor',4,['Castorseed']),('sunflower','Sunflower',4,['Sunflower']),('linseed','Linseed',4,['Linseed']),('safflower','Safflower',4,['Safflower']),('niger','Niger seed',4,['Nigerseed']),
 ('cotton','Cotton',5,['Cotton']),('jute','Jute and mesta',5,['Jute','Mesta','Sannhemp']),('sugarcane','Sugarcane',6,['Sugarcane']),('coconut','Coconut',7,['Coconut']),('arecanut','Arecanut',7,['Arecanut']),('guar','Guar',8,['Guarseed']),('tobacco','Tobacco',8,['Tobacco'])]
ix={n:i for i,c in enumerate(CR) for n in c[3]};SE={'Kharif':0,'Rabi':1,'Summer':2}
y1=a[a.year=='2024-2025'];y0=a[a.year=='2023-2024'];late=set(y0.state_name)-set(y1.state_name);X=pd.concat([y1,y0[y0.state_name.isin(late)]]);print('older year for',late)
A=collections.defaultdict(float);Pd=collections.defaultdict(float);lost=collections.Counter()
for r in X.itertuples():
    t=to(r)
    if not t:lost[r.state_name,r.district_name]+=r.area;continue
    for d,s in t:
        assert d in ID,d
        A[d,ix[r.crop_name],SE[r.season]]+=r.area*s;Pd[d,ix[r.crop_name]]+=(r.production if r.production==r.production else 0)*s
print('no district',lost)
b=pd.read_csv(B+'lang/apy.csv',low_memory=False,dtype={'district_code':str});b=b[(b.year=='2022-2023')&b.crop_name.isin(['Coconut','Arecanut'])&(b.season!='Total')];n2=collections.Counter()
for r in b.itertuples():
    t=to(r)
    if not t:n2[r.district_name]+=r.area;continue
    for d,s in t:A[d,ix[r.crop_name],3]+=r.area*s;Pd[d,ix[r.crop_name]]+=(r.production if r.production==r.production else 0)*s
print('no district (nuts)',n2)
tot=collections.Counter();pr=collections.Counter();sea=collections.defaultdict(lambda:[0]*4);byd=collections.defaultdict(collections.Counter);bys=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
for (d,c,s),v in A.items():tot[c]+=v;sea[c][s]+=v;byd[d][c]+=v;bys[c][d.split('-')[1]][0]+=v
for (d,c),v in Pd.items():pr[c]+=v;bys[c][d.split('-')[1]][1]+=v
print({CR[c][1]:(round(v/1e5,1),round(pr[c]/1e5,1)) for c,v in tot.most_common()},'all',round(sum(tot.values())/1e5))
# ---- the dots
kids=collections.defaultdict(list)
for k,p in CH.items():kids['d-'+p].append('d-'+k)
hil=lambda x,y:sum(((x>>i&1)|((y>>i&1)<<1))<<(2*i) for i in range(10))
Q=math.pi/180;SC=1000/((97.6-68)*Q);my=lambda y:np.log(np.tan(np.pi/4+y*Q/2));Y0=my(37.3);V['X']=(V.x-68)*Q*SC;V['Y']=(Y0-my(V.y))*SC
PEO=[];VG={d:g for d,g in V.groupby('d')};dots=[];order=sorted(byd,key=lambda d:(d.split('-')[1],hil(int(geo[ids.index(d)][1]*10),int(geo[ids.index(d)][2]*10))));err=collections.defaultdict(float)
for d in order:
    q=[VG[k] for k in [d]+kids[d] if k in VG]
    if not q:continue# Yanam: a town without villages
    g=pd.concat(q);w=g.sown.fillna(0).values.copy()
    pos=w[w>0]
    if len(pos)<.35*len(w) or not len(pos):w=g.tp.fillna(1).values+1.;PEO.append(d)# the census has next to no sown land here: spread by the people
    elif len(pos)>40:w=np.minimum(w,4*np.quantile(pos,.98))# single villages with more land than the whole district has
    o=np.argsort([hil(int((x-g.X.min())*20),int((y-g.Y.min())*20)) for x,y in zip(g.X,g.Y)]);cx=g.X.values[o];cy=g.Y.values[o];cw=np.cumsum(w[o])
    for s in range(4):
        L=[]
        for c in range(len(CR)):
            v=A.get((d,c,s),0)
            if not v:continue
            q=err[c,s]+v/UNIT;n=int(round(q)) if q>=.5 else 0;err[c,s]=q-n;L+=[c]*n
        if not L:continue
        rng.shuffle(L);n=len(L);t=(np.arange(n)+rng.random())/n*cw[-1];i=np.minimum(np.searchsorted(cw,t),len(cw)-1)
        for c,k in zip(L,i):dots.append((cx[k],cy[k],c|s<<5))
dots=np.array(dots);p=rng.permutation(len(dots));dots=dots[p];n=len(dots);assert dots[:,1].max()*55<65535;x=np.round(dots[:,0]*55).astype('<u2');y=np.round(dots[:,1]*55).astype('<u2');k=dots[:,2].astype('u1')
open(R+'data/fields.bin','wb').write(x.tobytes()+y.tobytes()+k.tobytes());print('dots',n,'land',n*UNIT/1e5,'bytes',5*n,collections.Counter((k>>5).tolist()))
# ---- where the water for the fields comes from, 2023–24
i=pd.read_csv(B+'lang/irr.csv',low_memory=False);i['district_code']=i.district_code.map(lambda v:'%03d'%v if v==v else '');c=pd.read_csv(B+'lang/cls.csv',low_memory=False);c['district_code']=c.district_code.map(lambda v:'%03d'%v if v==v else '')
i=i[(i.year=='2023-2024')&(i.irrigated_area_type=='Net Irrigated Area')&(i.irrigated_area>0)];c=c[(c.year=='2023-2024')&(c.land_use_metrics=='Net Area Sown')&(c.area>0)];KI={'Government':0,'Private':0,'Tubewell':1,'Other Well':2,'Tank':3,'Other Source':4};W=collections.defaultdict(lambda:[0]*5);N=collections.Counter();miss=collections.Counter()
for r in i.itertuples():
    t=to(r)
    if not t:miss[r.state_name,r.district_name,r.district_code]+=r.irrigated_area;continue
    for d,s in t:W[d][KI[r.area_sub_classification]]+=r.irrigated_area*s
for r in c.itertuples():
    t=to(r)
    if not t:miss[r.state_name,r.district_name,r.district_code]+=r.area;continue
    for d,s in t:N[d]+=r.area*s
print('water: districts',len(W),'sown',len(N),'missing',dict(miss));T=[sum(v[k] for v in W.values()) for k in range(5)];print('by source lakh ha',[round(q/1e5,1) for q in T],'net sown',round(sum(N.values())/1e5,1),'more than sown',[(d,round(sum(W[d])/N[d],2)) for d in W if N[d] and sum(W[d])>1.02*N[d]][:20],'without sown',[d for d in W if not N[d]])
pickle.dump((dict(W),dict(N),dict(A),dict(Pd),CR),open(B+'fields/tmp.pkl','wb'))

# ---- the figures
h=pd.read_csv(B+'lang/hort.csv',low_memory=False);h=h[(h.year=='2024-25')&(h.estimate_type=='Final Estimates')&h.production.notna()&(h.production>0)];ST={'Andaman And Nicobar Islands':'an','Andhra Pradesh':'ap','Arunachal Pradesh':'ar','Assam':'as','Bihar':'br','Chandigarh':'ch','Chhattisgarh':'cg','Goa':'ga','Gujarat':'gj','Haryana':'hr','Himachal Pradesh':'hp','Jammu And Kashmir':'jk','Jharkhand':'jh','Karnataka':'ka','Kerala':'kl','Ladakh':'la','Lakshadweep':'ld','Madhya Pradesh':'mp','Maharashtra':'mh','Manipur':'mn','Meghalaya':'ml','Mizoram':'mz','Nagaland':'nl','Odisha':'od','Puducherry':'py','Punjab':'pb','Rajasthan':'rj','Sikkim':'sk','Tamil Nadu':'tn','Telangana':'ts','The Dadra And Nagar Haveli And Daman And Diu':'dn','Tripura':'tr','Uttar Pradesh':'up','Uttarakhand':'uk','West Bengal':'wb','Delhi':'dl'}
assert set(h.state_name)<=set(ST),set(h.state_name)-set(ST)
HN={('Fruits','Mango'):'Mangoes',('Fruits','Banana'):'Bananas',('Fruits','Apple'):'Apples',('Citrus','Mandarin (M.Orange, Kinnow, Orange)'):'Oranges and kinnow',('Citrus','Sweet Orange (Malta, Mosambi)'):'Sweet limes',('Citrus','Lime/Lemon'):'Lemons and limes',('Fruits','Grapes'):'Grapes',('Fruits','Guava'):'Guavas',('Fruits','Papaya'):'Papayas',('Fruits','Pomegranate'):'Pomegranates',('Fruits','Watermelon'):'Watermelons',('Fruits','Pineapple'):'Pineapples',('Fruits','Litchi'):'Litchis',('Fruits','Walnut'):'Walnuts',('Fruits','Jackfruit'):'Jackfruit',('Fruits','Makhana (Euryale Ferox/Foxnut)'):'Makhana (fox nuts)',('Fruits','Strawberry'):'Strawberries',('Fruits','Almond'):'Almonds',
 ('Plantation','Cashewnut'):'Cashew nuts',('Plantation','Cocoa'):'Cocoa',('Plantation','Betel Leaves'):'Betel leaves',('Spices','Black Pepper'):'Black pepper',('Spices','Cardamom'):'Cardamom',('Spices','Cumin'):'Cumin',('Spices','Coriander'):'Coriander',('Spices','Garlic'):'Garlic',('Spices','Ginger'):'Ginger',('Spices','Turmeric'):'Turmeric',('Spices','Red Chilli'):'Red chillies',('Spices','Red Chillies'):'Red chillies',('Spices','Fennel'):'Fennel',('Spices','Fenugreek'):'Fenugreek',('Spices','Saffron'):'Saffron',('Vegetables','Potato'):'Potatoes',('Vegetables','Onion'):'Onions',('Vegetables','Tomato'):'Tomatoes',('Vegetables','Brinjal'):'Brinjals',('Vegetables','Okra/Ladyfinger'):'Okra',('Vegetables','Cauliflower'):'Cauliflower',('Vegetables','Cabbage'):'Cabbage',('Vegetables','Peas'):'Peas',('Vegetables','Tapioca'):'Tapioca',('Vegetables','Mushroom'):'Mushrooms',('Vegetables','Carrot'):'Carrots',('Honey','Honey'):'Honey',('Flowers','Rose'):'Roses',('Flowers','Marigold'):'Marigolds',('Flowers','Jasmine'):'Jasmine'}
print('other fruit names',[k for k in h.groupby(['crop_category','crop_name']).groups if k not in HN])
HO=[]
for (cat,n),g in h.groupby(['crop_category','crop_name']):
    if (cat,n) not in HN:continue
    t=g.production.sum();k=g.sort_values('production',ascending=False).head(3);HO.append([HN[cat,n],{'Citrus':0,'Fruits':0,'Vegetables':1,'Spices':2}.get(cat,3),round(float(t),1),[[ST[r.state_name],round(100*r.production/t)] for r in k.itertuples()]])
HO.sort(key=lambda r:(r[1],-r[2]));print(len(HO),[(r[0],r[2],r[3][0]) for r in HO])
num=lambda v:int(round(v));CJ=[]
for c,(i_,n,g,_) in enumerate(CR):
    S=sorted(bys[c].items(),key=lambda q:-q[1][1])[:8];E=sorted(((d,A2[c],Pd[d,c]) for d,A2 in byd.items() if A2[c]>0),key=lambda q:-q[2])[:12]
    CJ.append([i_,n,g,num(tot[c]),num(pr[c]),[num(q) for q in sea[c]],[[s,num(v[0]),num(v[1])] for s,v in S],[[d,num(v),num(p)] for d,v,p in E]])
DJ={}
for d,q in byd.items():
    L=[]
    for c,v in q.most_common(9):
        if v>=.5:L+=[c,num(v),num(Pd[d,c])]
    if L:DJ[d]=[num(sum(q.values()))]+L
NW=collections.defaultdict(list);nm={k:n for k,n in a.groupby('district_code').district_name.last().items()}
for k,L in part.items():
    for d,_ in L:NW[d].append({'760':'Manendragarh-Chirmiri-Bharatpur'}.get(k,nm[k]))
WJ={d:[num(N.get(d,0))]+[num(q) for q in v] for d,v in W.items()}
for d in N:
    if d not in WJ and d.split('-')[1] not in('mh','wb','dl','mn','ld'):print('sown but no irrigation',d,round(N[d]))
late2=sorted(ST[s] for s in late);J=dict(c=CJ,d=DJ,w=WJ,h=HO,q={'d-'+k:'d-'+v for k,v in CH.items()},n=dict(NW),o=late2);s_=json.dumps(J,ensure_ascii=False,separators=(',',':'));open(R+'data/fields.json','w').write(s_);import gzip;print('json',len(s_),len(gzip.compress(s_.encode())),'crop districts',len(DJ),'without',[i for i in ids if i not in DJ and i not in J['q']])

print('spread by people',len(PEO),sorted(collections.Counter(d.split('-')[1] for d in PEO).items()))

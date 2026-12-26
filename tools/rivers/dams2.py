# the dam list from the government's own register (National Dam Safety Authority, December 2025),
# with the older national list of about 2017 only for positions, river names and tidier spellings,
# and with what the Central Electricity Authority and the news add
import pickle,re,math,collections as C,difflib,sys
B='./rv/';sys.path.insert(0,B)
import dams as DM
S=dict(DM.S)
S['par']=['Pare project: Central Electricity Regulatory Commission, 2020, and the register of dams',DM.S['par'][1]];S['pb2'][0]='Parbati II project: NHPC, April 2025, and the register of dams'
S['ndsa']=['Register of dams: National Dam Safety Authority, December 2025','https://nwdp.nwic.gov.in/dataset/dam']
S['wold']=['Register of dams, National Dam Safety Authority, December 2025. The year is from the older national list on India-WRIS','https://nwdp.nwic.gov.in/dataset/dam']
S['wris']=['Rivers: India-WRIS, Central Water Commission, about 2017','https://github.com/yashveeeeeeer/india-geodata']
S['kute']=['Kutehr power station: Energetica India, August 2025, and the register of dams','https://www.energetica-india.net/news/jsw-energy-fully-commissions-240-mw-kutehr-hydro-plant-in-himachal-pradesh']
S['tido']=['Tidong power station: Power Line, June 2026, and the register of dams','https://powerline.net.in/2026/06/16/jsw-energy-commissions-150-mw-tidong-hydropower-project-in-himachal-pradesh/']
S['anna']=['Annamayya dam: Deccan Chronicle, December 2022, and the register of dams','https://deccanchronicle.com/nation/in-other-news/151222/tenders-to-restore-annamayya-project.html']
AB=r'(?:M\.? ?I\.? ?P\.?|L\.? ?M\.? ?I\.?|M\.? ?I\.?|S\.? ?T\.?|P\.? ?T\.?|M\.? ?P\.?)'
def rn(s):
    s=re.sub(r'\s+',' ',(s or '').replace('\xa0',' ')).strip()
    s=re.sub(r'(?i)\(\s*(?:distt?\.?|district)\b[^)]*\)?','',s);s=re.sub(r'(?i)\(\s*(?:without canal|canal less|v|m|mi|m\.i\.? ?|p\.t\.|s\.t\.|lmi|medium|major|minor|ujvnl|nhpc|bbmb|sjvnl|gmr|hpseb|mpseb|eb|kwa|phe|bk|kh|kb|kd|n\.s\.r\.s\.p|s\.h\.e\.s|p\.j\.p|srsp|n\.f|main|large)\s*\)','',s)
    s=re.sub(r'(?i)^(?:'+AB+r')\s*(?:tank)?\s*(?:at\b|,|-|:)?\s*(?=[A-Za-z(]{3})','',s) if re.match(r'(?i)^(?:M\.? ?I\b\.?|S\.? ?T\b\.?|P\.? ?T\b\.?|L\.? ?M\.? ?I\b\.?)(?![a-z])',s) else s
    s=re.sub(r'(?i)^(storage tank|percolation tank|minor irrigation tank)\s+(?=\w{4})','',s)
    s=re.sub(r'(?i)\s*\b(?:H\.? ?L\.? ?B(?:arrage)?\.?|High Level Barrage)$',' Barrage',s)
    for _ in range(3):
        s=re.sub(r'(?i)[\s,(-]+(?:'+AB+r')\)?\s*(?:tank|project|scheme|dam)?\s*$','',s) if re.search(r'(?i)[\s,(-](?:M\.? ?I\.? ?P\.?|L\.? ?M\.? ?I\.?|M\.? ?I\.?|S\.? ?T\.?|P\.? ?T\.?|M\.? ?P\.?)\)?\s*(?:tank|project|scheme|dam)?\s*$',s) else s
        s=re.sub(r'(?i)\s*[,(-]?\s*\b(?:(?:storage|percolation|minor|m\.?i\.?)\s+tank|pazar talav|(?:major |medium |minor |multipurpose |irrigation |irr\.? |cum |drinking |water |hydro ?electric |hydro |hydel |power |lift |supply )+(?:project|proj\.?|scheme|dam)|project|proj\.?|hep|hpp|scheme)\s*(?:\((?:major|medium|minor)\))?\s*$','',s)
    s=re.sub(r'(?i)\s+(?:S\.? ?T\.?)\s*[- ]?(\d)$',r' \1',s)
    s=DM.name(s);s=re.sub(r'\s*-\s*(\d+)$',r' \1',s);s=re.sub(r'\s*\bNo\.? ?-? ?(\d+)$',r' \1',s);s=re.sub(r'(?i)\s*\breservoir$','',s) if len(re.sub(r'(?i)\s*\breservoir$','',s))>3 else s
    s=re.sub(r'\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix)\b',lambda m:m[0].upper(),s);s=re.sub(r'\s+',' ',s).strip(' ,.-:(')
    if s.count('(')>s.count(')'):s+=')'
    return (s[0].upper()+s[1:]) if s else s

for k,n,u in(('nsd','Nagarjuna Sagar Dam','Nagarjuna_Sagar_Dam'),('bal','Balimela dam','Balimela_Reservoir'),('bha','Bhatsa Dam','Bhatsa_Dam'),('mor','Morbe Dam','Morbe_Dam'),('pan','Panshet Dam','Panshet_Dam'),('chi','Chilewadi Dam','Chilewadi_Dam'),('jak','Jakham Dam','Jakham_Dam'),('ney','Neyyar Dam','Neyyar_Dam'),('man','Manikdoh Dam','Manikdoh_Dam'),('cht','Chitri Dam','Chitri_Dam'),('mul','Mulshi Dam','Mulshi_Dam'),('bar','Barvi Dam','Barvi_Dam'),('taw','Tawa Dam','Tawa_Reservoir')):S[k]=[n+': Wikipedia, and the register of dams','https://en.wikipedia.org/wiki/'+u]
S['cea'][0]='Hydro projects being built: Central Electricity Authority, 30 November 2026'
NEW="new('Dibang','AR',95.7708,28.3375,'Dibang',278,1,2032,'When finished it will be the tallest dam in India',2880)\nnew('Teesta VI','SK',88.46,27.22,'Teesta',0,1,2029,'',500);new('Rangit IV','SK',88.28,27.22,'Rangit',0,1,2027,'',120)\nnew('Ratle','JK',75.8052,33.1819,'Chenab',133,1,2028,'',850)\nnew('Kiru','JK',75.9557,33.3453,'Chenab',135,1,2027,'',624);new('Kwar','JK',75.8840,33.3546,'Chenab',109,1,2028,'',540)\nnew('Sunni','HP',77.12,31.24,'Sutlej',0,1,2029,'',382)\nnew('Tapovan Vishnugad','UK',79.628,30.494,'Dhauliganga',0,1,2029,'',520);new('Rammam III','WB',88.09,27.13,'Rammam',0,1,2029,'',120)\nnew('Heo','AR',94.17,28.59,'Yarjep',0,1,2029,'',240);new('Tato I','AR',94.32,28.55,'Yarjep',0,1,2029,'',186);new('Tato II','AR',94.42,28.52,'Siyom',0,1,2031,'',700)\nnew('Chanju III','HP',76.25,32.72,'Chanju',0,1,2028,'',48);new('Mankulam','KL',76.93,10.10,'Melachery',0,1,2029,'',40)\nnew('Lower Kopili','AS',92.78,25.66,'Kopili',0,1,2027,'',120);new('Parnai','JK',74.24,33.66,'Suran',0,1,2027,'',37.5)\nnew('Daudhan, Ken–Betwa link','MP',79.86,24.615,'Ken',96.7,1,2030,'It will send water from the Ken to the Betwa',0,q='kbl')\nnew('Renukaji','HP',0,0,'Giri',148,1,2030,'It will store water for Delhi',0,q='mega');new('Jamrani','UK',0,0,'Gola',130.6,1,2028,'The Union Cabinet approved it in October 2023',0,q='jamr')\nnew('Kishau','UK',0,0,'Tons',236,2,0,'',0,q='mega')\nPS='Pumped storage: water is pumped up when power is plentiful and let down when it is needed'\nfor n,s,x,y,r,a,mw in[('Upper Sileru','AP',82.02,18.02,'Machkund',2029,1350),('Kamalapadu','AP',77.31,14.93,'',2030,950),('Sharavathi','KA',74.79,14.13,'Sharavathi',2032,2000),('Kundah','TN',76.66,11.33,'Kundah',2027,500),('Gandhi Sagar','MP',75.47,24.55,'',2027,1920),('Chitravathi','AP',77.95,14.56,'Chitravathi',2027,500),('Bhivpuri','MH',73.45,18.90,'',2029,1000),('Saundatti','KA',75.03,15.82,'',2028,1600),('Bhavali','MH',73.57,19.62,'',2030,1500),('Gandikota','AP',78.27,14.83,'Pennar',2029,1000),('Tarali','MH',73.86,17.52,'Tarali',2029,1500),('Saidongar, Karjat','MH',73.44,19.0,'',2029,3000)]:\n    o=dict(n=n+' pumped storage',s=s,r=r,x=x,y=y,h=0.,a=a,st=1,q='cea',t=PS,mw=mw,ty=None,y2=0,use=0,cap=0,pic='',ba=None,same=None);O.append(o)"
OKP={'UP381HH0171'}
BADC={'HP33HH0010'}
USE=['Irrigation','Water Supply','Hydropower','Flood Control','Fishing','Tourism','Industrial','Navigation']
# names by hand, by the register's own code
NM={'AP01HH0157':'Sunkesula, Veligonda project','AP01HH0158':'Gottimukkala, Veligonda project','AP01HH0159':'Kakarla, Veligonda project','CG03HH0173':'Hasdeo Bango','MP374LH1759':'Bargi','AP01HH0151':'SPVB Reservoir, Telugu Ganga project','JK30HH0012':'Sewa II','MH333LH3797':'Gautami Godavari','RA11HH0134':'Jakham','HP43HH0013':'Karcham Wangtoo','AP01LH0139':'Palair','UA35VH0016':'Lakhwar','JK20VH0013':'Pakal Dul','AS30HH0005':'Subansiri Lower','HP32VH0014':'Koldam','HP33HH0019':'Luhri I','HP59HH0026':'Shongtong Karcham','HP75MH0031':'Tidong I','HP326HH0030':'Dhaulasidh','HP173MH0029':'Kutehr','UA320HH0046':'Vishnugad Pipalkoti','PB26HH0015':'Shahpurkandi','AP652HH0184':'Polavaram','HP30HH0016':'Parbati II','AP01MH0129':'Annamayya','TL169MH0185':'Medigadda (Lakshmi) Barrage','TL169MH0186':'Annaram (Saraswathi) Barrage','TL169MH0187':'Sundilla (Parvathi) Barrage','AS48HH0002':'Khandong','AS48HH0003':'Umrong','AS47HH0004':'Karbi Langpi (Hatidubi)','AR16HH0001':'Panyor Lower (Ranganadi)','ML22HH0002':'Umiam, concrete dam','ML22MH0003':'Kyrdemkulai','ML22HH0004':'Nongkhyllem','ML22HH0005':'Mawphlang','ML22HH0006':'Myntdu-Leshka','ML22HH0007':'Nongmahir','ML22HH0008':'Umiam, earth dam','ML47HH0010':'Ganol','NL46HH0001':'Doyang','HP19VH0002':'Pong','HP43MH0007':'Baspa II','SK30HH0002':'Teesta V','SK587MH0009':'Teesta III','WB30HH0029':'Teesta Low Dam III','WB30HH0030':'Teesta Low Dam IV','UA93MH0044':'Pashulok Barrage','UA94MH0047':'Naitwar Mori','UA93HH0043':'Joshiyara Barrage, Maneri Bhali II','UA25HH0010':'Maneri','UA34VH0012':'Tehri','JK30VH0003':'Salal, rockfill dam','JK30VH0004':'Salal, concrete dam','JK30HH0005':'Uri I Barrage','WB200HH0034':'Purulia, upper dam','WB200HH0035':'Purulia, lower dam','MZ528MH0002':'Serlui B','TL169HH0192':'Komaravelli Mallanna Sagar'}
FIXY={'nagarjunasagar':(1967,'nsd'),'balimela':(1977,'bal'),'bhatsa':(1983,'bha'),'morbe':(2006,'mor'),'panshet':(1972,'pan'),'chilevadi':(2000,'chi'),'jakham':(1986,'jak'),'neyar':(1958,'ney'),'manikdoh':(1984,'man'),'chitri':(2001,'cht'),'mulshi':(1927,'mul'),'barvi':(1978,'bar'),'tava':(1978,'taw')}
key=lambda s:re.sub(r'(.)\1',r'\1',re.sub(r'[^a-z]','',re.sub(r'\(.*?\)','',s).lower())).replace('w','v')
def riv(s):
    s=re.sub(r'\s+',' ',s or '').strip(' .,')
    if re.match(r'(?i)^(local|loacal|locall|nil|na|n/a|nalla|nallah|nala|unknown|gujarat|not|no)\b',s) or s[:1]=='-' or len(s)<3:return''
    return s.title() if s.isupper() or s.islower() else s
def copies(P,O,M):
    # in Maharashtra dams of one name were given one and the same year, storage and spillway; only the one the older list confirms keeps them
    k=lambda s:re.sub(r'[^a-z]','',re.sub(r'\(.*?\)','',s).lower())[:6];G=C.defaultdict(list);bad=set()
    for i,p in enumerate(P):
        if p['gs_st_cap'] and p['ds_sp_cap']:G[k(p['dm_name']),p['gs_st_cap'],p['ds_sp_cap']].append(i)
    for L in G.values():
        far=[i for i in L if any(math.hypot((P[i]['x']-P[j]['x'])*.92,P[i]['y']-P[j]['y'])*111>12 for j in L)]
        if len(far)<2:continue
        ok=[i for i in far if i in M and O[M[i]]['a'] and abs(O[M[i]]['a']-(P[i]['cmp_year'] or 0))<=1]
        bad|=set(far)-set(ok if len(ok)==1 else [])
    return bad
PLC=C.Counter()
PLH={('GJ',2020):'The register gives the year 2020 for 75 dams of Gujarat, most of them much older, so no year is shown',('AP',2023):'The register gives the year 2023 for ten older dams of Andhra Pradesh, so no year is shown'}
def named(L):
    import nd10x;return nd10x.near(L)
def load(verbose=0):
    P,O,M=pickle.load(open(B+'ndm2.pkl','rb'));from geo import layer
    import shapely
    PP,G=layer('./site/data/local.json','d');ID=[p['i'] for p in PP]
    import nd6x
    copied=copies(P,O,M)
    fd=nd6x.maker(PP);D=[];left=[];n=C.Counter();TR=shapely.STRtree(G)
    old=DM.load();op={(o['n'],o['s']):o for o in old}
    for i,p in enumerate(P):
        o=O[M[i]] if i in M else None;s=p['s'].upper();q='ndsa'
        # where it stands: the register's own position, unless it contradicts its district and the older list has a better one
        x,y=p['x'],p['y'];ks=[k for k in(fd(p['s'],p['district']),fd(p['s'],o['dt']) if o else None) if k is not None]
        far=lambda a,b:min([G[k].distance(shapely.Point(a,b))*108 for k in ks],default=None)
        a=far(x,y);c=far(o['x'],o['y']) if o else None
        if a is not None and a>=8 and c is not None and c<8:x,y=o['x'],o['y'];n['older position']+=1
        elif o is None and(a is not None and a>=10 or p['off']>3) and p['PIC'] not in OKP and not named(p):left.append(p);n['left out']+=1;continue
        # its name
        nn=rn(p['dm_name']);on=rn(o['n']) if o else ''
        if p['PIC'] in NM:nm=NM[p['PIC']]
        elif o and difflib.SequenceMatcher(None,key(on),key(nn)).ratio()>=.6:nm=on
        else:nm=nn
        h=float(p['ht_found'] or 0)
        # its years
        yr=yr0=int(p['cmp_year'] or 0);ph='';y2=0;oy=o['a'] if o else 0;st=0
        if not yr and oy and o['st'] in('Completed','Constructed',None) and not re.search('Velegonda|Pendlipakala',p['dm_name']):yr=oy;n['year from the older list']+=1;q='wold'
        elif yr>=2017 and oy and oy<=2016:yr=oy;q='wold';n['finished on the list of 2017 already']+=1
        elif(s,yr)in PLH:PLC[s]+=1;yr=0;ph=PLH[s,yr0];n['one year for many dams, blank']+=1
        elif yr and oy and abs(yr-oy)>5:yr,y2=max(yr,oy),min(yr,oy);n['two years']+=1
        if i in copied:n['copied figures dropped']+=1;yr=oy;y2=0;q='wold' if oy else 'ndsa'
        elif not yr and not ph:st=1
        k=key(nm)
        if k in FIXY and y2 and h>=40:yr,q=FIXY[k];y2=0;n['third source']+=1
        r=riv(o['rv']) if o else '';r=r or riv(p['river']);cap=p['gs_st_cap'] or 0
        if cap/max(1,h)**2>3 and 'Saddle' not in p['dm_name'] or p['PIC'] in BADC or i in copied or cap and cap in(p['frl'],p['mx_wt_lel']):n['storage left blank']+=1;cap=0
        u=sum(1<<j for j,w in enumerate(USE) if w in p['purpose'].split(' / '))
        D.append(dict(n=nm,s=s,r=r,x=x,y=y,h=h,a=yr,y2=y2,st=st,q=q,t=ph or('The register repeats the figures of another dam of this name here, so year and water are left out' if i in copied and not yr else ''),mw=0,ty=None,use=u,cap=cap,pic=p['PIC'],ba=p['basin'],same=p.get('same')))
    X={o['pic']:o for o in D};X['HP43HH0013']['r']='Sutlej';X['AR16HH0004'].update(a=2018,q='par')
    def up(c,**k):X[c].update(k)
    up('AS30HH0005',st=0,a=2025,r='Subansiri',mw=2000,q='sub',t='The first unit started in December 2025 and five of its eight units were running by October 2026')
    up('JK20VH0013',st=1,a=2027,r='Marusudar',mw=1000,q='cea',t='The tallest of four dams being built in Kishtwar district');up('HP33HH0019',st=1,a=2030,r='Sutlej',mw=210,q='cea');up('HP326HH0030',st=1,a=2027,r='Beas',mw=66,q='cea')
    up('UA320HH0046',st=1,a=2028,r='Alaknanda',mw=444,q='cea');up('AP652HH0184',st=1,a=2027,r='Godavari',mw=960,q='pola',t='About 90% of the work was done by September 2026. The gaps in the dam are to be closed by June 2027 and the power station is due in January 2028')
    up('HP59HH0026',st=1,a=2028,r='Sutlej',mw=450,q='cea');up('PB26HH0015',st=1,a=2028,r='Ravi',mw=206,q='cea',t='Its power station is due in June 2028');up('UA35VH0016',st=1,a=2034,r='Yamuna',mw=300,q='cea')
    up('HP30HH0016',st=0,a=2025,r='Parbati',q='pb2');up('HP173MH0029',st=0,a=2025,r='Ravi',mw=240,q='kute');up('HP75MH0031',st=0,a=2026,r='Tidong',mw=150,q='tido')
    up('AP01MH0129',st=2,a=0,y2=0,h=0.,cap=0,use=0,r='Cheyyeru',q='anna',t='The first dam here, 25 m high, broke in the flood of 19 November 2021. A larger one is planned in its place')
    up('MH295LH3560',n='Tulsi',h=26.,cap=0,use=2,a=1879,y2=0,q='wold',t='Its height is from the older list too')
    def new(n,s,x,y,r,h,st,a,t='',mw=0,q='cea',old=None):
        if not x:o=op[old or n,s];x,y=o['x'],o['y']
        D.append(dict(n=n,s=s,r=r,x=x,y=y,h=float(h or 0),a=a,y2=0,st=st,q=q,t=t,mw=mw,ty=None,snap=1,use=0,cap=0,pic='',ba=None,same=None))
    # dams that hold back one lake: its water is counted once
    big=sorted([o for o in D if o['cap']>=3],key=lambda o:(-o['h'],-o['cap']));seen=C.defaultdict(list)
    for o in big:
        o['same']=0
        for q in seen[round(o['cap'])]+seen[round(o['cap'])-1]+seen[round(o['cap'])+1]:
            d=math.hypot((q['x']-o['x'])*.92,q['y']-o['y'])*111
            if q['cap']==o['cap'] and d<45 or abs(q['cap']-o['cap'])<=.001*o['cap'] and d<12:o['same']=1;n['shares a lake']+=1;break
        if not o['same']:seen[round(o['cap'])].append(o)
    exec(NEW,dict(new=new,O=D));n['register']=len(X);n['all']=len(D)
    if verbose:print(n)
    load.left=left;return D
if __name__=='__main__':
    D=load(1);print(C.Counter(o['st'] for o in D),'no year in use',sum(not o['a'] and not o['st'] for o in D),'two years',sum(bool(o['y2']) for o in D),'river',sum(bool(o['r']) for o in D),'left',len(load.left),C.Counter(o['q'] for o in D))
    if len(sys.argv)>1:
        for o in sorted(D,key=lambda o:-o['h'])[:int(sys.argv[1])]:print(o['h'],o['n'],o['s'],o['a'],o['y2'] or '',o['r'],o['cap'],'st',o['st'],o['q'],o['pic'])
    pickle.dump((D,load.left),open(B+'d2.pkl','wb'))

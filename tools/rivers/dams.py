# the dam list: names tidied, wrong heights left out, and what has been built or begun since
import pyarrow.parquet as pq,re,collections as C,numpy as np
B='./rv/'
def name(s):
    s=re.sub(r'\s+',' ',s or '').strip()
    F={'Sardar Sarover_Gujarat Dam':'Sardar Sarovar','Idukki (Eb)/Idukki Arch Dam':'Idukki','Subansiri Lower He (Nhpc) Dam':'Subansiri Lower','Minimata (Hasdeo) Bango Dam':'Hasdeo Bango','Rani Avanti Bai Sagar (Bargi (Nvda) Dam':'Bargi','Lower : Ppsp Dam':'Purulia, lower dam','Upper Dam: Ppsp':'Purulia, upper dam','Teesta -V (Nhpc) Dam':'Teesta V','Vishnu Gad Pipalkoti Hep':'Vishnugad Pipalkoti','Karchham-Wangtoo Dam':'Karcham Wangtoo','Bichomdam':'Bichom','Ps Velegonda Project Kakarla Dam':'Kakarla, Veligonda project','Kol Dam':'Koldam','Kishenganga Dam':'Kishanganga','Madikheda (Mohini Sagar ) Dam':'Madikheda','Donkarai ( S.H.E.S) Dam':'Donkarai','Forebay Lower Sileru ( S.H.E.S) Dam':'Lower Sileru forebay','Parbati Ii Dam':'Parbati II','Shahpur Kandi Dam':'Shahpurkandi','Srisailam (N.S.R.S.P) Dam':'Srisailam','Doyang Hep Dam':'Doyang','Nathpa Jhakri (Sjvnl) Dam':'Nathpa Jhakri','Salal (Rockfill And Concrete ) Dam':'Salal','Kallada (Parappar) (Id) Dam':'Kallada','Bhaunrat Dan':'Bhaunrat'}
    if s in F:return F[s]
    s=re.sub(r'\((?:\s*(?:nhpc|eb|id|nvda|nhdc|sjvnl|hpseb|ujvn|n\.s\.r\.s\.p|s\.h\.e\.s|od|s\.t|t\.m\.i\.p|m\.i\.p|gated|mi|wrd|medium|major|minor|l\.i\.s|m)\s*\.?)\)','',s,flags=re.I)
    s=re.sub(r'\b(Hydro Electrict|Hydro Electric) *Project\b','Hydro',s);s=re.sub(r'\bM\.? ?I\.? ?P\.?$','',s);s=re.sub(r'\bHep\b','',s)
    s=re.sub(r'\bDam\s*$','',s.strip()).strip();s=re.sub(r'\bDam\s*$','',s).strip()
    s=re.sub(r'\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix)\b',lambda m:m[0].upper(),s);s=re.sub(r'\s*\(\s*',' (',s);s=re.sub(r'\s*\)',')',s);s=re.sub(r'\s+,',',',s);s=re.sub(r'\s*-\s*(?=[IVX]+$)',' ',s);s=re.sub(r'\s{2,}',' ',s).strip(' ,.-:')
    s=re.sub(r'\s*\((?:V|V&M|Srsp|K\.N\.R\.|I D|Kd|D|S\.F|Kwa|New|Paithon Dam|Mp|Jaypee)\)','',s)
    if '/' in s:
        a=s.split('/')[0].strip(' .,(');s=a if len(a)>=4 else s
    s=re.sub(r'-I Dam$','',s);s=re.sub(r'\s{2,}',' ',s).strip(' ,.-:')
    if s.count('(')>s.count(')'):s+=')'
    return s
def num(v):
    try:return float(v)
    except:return 0.
def load():
    T=pq.read_table(B+'wris/WRIS_Dams.parquet').to_pylist();O=[]
    for r in T:
        y=re.search(r'\d{4}',str(r['dm_cmp_yr'] or ''));y=int(y[0]) if y else 0;h=num(r['dm_height']);n=name(r['dm_name'])
        rv=re.sub(r'\s+',' ',(r['rivcode'] or '')).strip(' .,');rv='' if re.match(r'(?i)^(-|local|loacal|locall|nil|na|nalla|nallah|unknown|gujarat)\b',rv) or rv in('-','') else rv.title() if rv.isupper() or rv.islower() else rv
        st={'Completed':0,'Constructed':0,'Under Construction':1,'Proposed':2}.get(r['dm_status'],0)
        if h>90 and n in('Katangi','Virat Sagar','Nagi'):h=0
        O.append(dict(n=n,s=r['state'],r=rv,x=r['bbox']['xmin'],y=r['bbox']['ymin'],h=h,a=y,st=st,q='wris',t='',mw=0,ty=r['dm_type']))
    X={(o['n'],o['s']):o for o in O}
    # finished since, or with a year the list leaves out
    for k,v in {('Sardar Sarovar','GJ'):dict(st=0,a=2017,q='ssd'),('Kishanganga','JK'):dict(st=0,a=2018,r='Kishanganga',q='kgd'),('Koldam','HP'):dict(a=2015,q='kol'),('Karcham Wangtoo','HP'):dict(a=2011,r='Sutlej',q='kwa'),('Koteshwar','UK'):dict(a=2011,q='kot'),('Purulia, lower dam','WB'):dict(a=2008,q='pur'),('Purulia, upper dam','WB'):dict(a=2008,q='pur'),('Doyang','NL'):dict(a=2000,q='doy'),('Chamera III','HP'):dict(a=2012,q='chm'),('Ranganadi','AR'):dict(a=2001,r='Ranganadi',q='ran'),('Vyasi','UK'):dict(a=2022,r='Yamuna',q='vya'),('Bajoli Holi','HP'):dict(a=2022,r='Ravi',q='baj'),('Bichom','AR'):dict(a=2020,r='Bichom',q='bic'),('Pare','AR'):dict(a=2018,r='Pare',q='par'),('Parbati II','HP'):dict(st=0,a=2025,q='pb2'),('Bhakra','HP'):dict(h=226.,r='Sutlej',q='bhk')}.items():
        assert k in X,k;X[k].update(v)
    def new(n,s,x,y,r,h,st,a,t='',mw=0,q='cea',old=None):
        o=X.get((old or n,s))
        if o:o.update(n=n,st=st,a=a,t=t,mw=mw,q=q,**({'r':r} if r else {}),**({'h':float(h)} if h else {}))
        else:o=dict(n=n,s=s,r=r,x=x,y=y,h=float(h or 0),a=a,st=st,q=q,t=t,mw=mw,ty=None,snap=1);O.append(o);X[n,s]=o
        return o
    new('Subansiri Lower','AR',94.2586,27.5536,'Subansiri',130,0,2025,'The first unit started in December 2025 and five of its eight units were running by October 2026',2000,q='sub')
    new('Dibang','AR',95.7708,28.3375,'Dibang',278,1,2032,'When finished it will be the tallest dam in India',2880)
    new('Teesta VI','SK',88.46,27.22,'Teesta',0,1,2029,'',500);new('Rangit IV','SK',88.28,27.22,'Rangit',0,1,2027,'',120)
    new('Ratle','JK',75.8052,33.1819,'Chenab',133,1,2028,'',850);new('Pakal Dul','JK',75.8136,33.4572,'Marusudar',167,1,2027,'The tallest of four dams being built in Kishtwar district',1000)
    new('Kiru','JK',75.9557,33.3453,'Chenab',135,1,2027,'',624);new('Kwar','JK',75.8840,33.3546,'Chenab',109,1,2028,'',540)
    new('Luhri I','HP',0,0,'Sutlej',80,1,2030,'',210,old='Luhri');new('Dhaulasidh','HP',76.44,31.81,'Beas',0,1,2027,'',66);new('Sunni','HP',77.12,31.24,'Sutlej',0,1,2029,'',382)
    new('Vishnugad Pipalkoti','UK',0,0,'Alaknanda',65,1,2028,'',444);new('Tapovan Vishnugad','UK',79.628,30.494,'Dhauliganga',0,1,2029,'',520);new('Rammam III','WB',88.09,27.13,'Rammam',0,1,2029,'',120)
    new('Heo','AR',94.17,28.59,'Yarjep',0,1,2029,'',240);new('Tato I','AR',94.32,28.55,'Yarjep',0,1,2029,'',186);new('Tato II','AR',94.42,28.52,'Siyom',0,1,2031,'',700)
    new('Polavaram','AP',81.6514,17.2892,'Godavari',39.3,1,2027,'About 90% of the work was done by September 2026. The gaps in the dam are to be closed by June 2027 and the power station is due in January 2028',960,q='pola')
    new('Shongtong Karcham','HP',78.26,31.555,'Sutlej',0,1,2028,'',450);new('Chanju III','HP',76.25,32.72,'Chanju',0,1,2028,'',48);new('Mankulam','KL',76.93,10.10,'Melachery',0,1,2029,'',40)
    new('Lower Kopili','AS',92.78,25.66,'Kopili',0,1,2027,'',120);new('Parnai','JK',74.24,33.66,'Suran',0,1,2027,'',37.5);new('Shahpurkandi','PB',0,0,'Ravi',54.5,1,2028,'Its power station is due in June 2028',206)
    new('Lakhwar','UK',77.9144,30.5208,'Yamuna',204,1,2034,'',300)
    new('Daudhan, Ken–Betwa link','MP',79.86,24.615,'Ken',96.7,1,2030,'It will send water from the Ken to the Betwa',0,q='kbl')
    new('Renukaji','HP',0,0,'Giri',148,1,2030,'It will store water for Delhi',0,q='mega');new('Jamrani','UK',0,0,'Gola',130.6,1,2028,'The Union Cabinet approved it in October 2023',0,q='jamr')
    new('Kishau','UK',0,0,'Tons',236,2,0,'',0,q='mega')
    PS='Pumped storage: water is pumped up when power is plentiful and let down when it is needed'
    for n,s,x,y,r,a,mw in[('Upper Sileru','AP',82.02,18.02,'Machkund',2029,1350),('Kamalapadu','AP',77.31,14.93,'',2030,950),('Sharavathi','KA',74.79,14.13,'Sharavathi',2032,2000),('Kundah','TN',76.66,11.33,'Kundah',2027,500),('Gandhi Sagar','MP',75.47,24.55,'',2027,1920),('Chitravathi','AP',77.95,14.56,'Chitravathi',2027,500),('Bhivpuri','MH',73.45,18.90,'',2029,1000),('Saundatti','KA',75.03,15.82,'',2028,1600),('Bhavali','MH',73.57,19.62,'',2030,1500),('Gandikota','AP',78.27,14.83,'Pennar',2029,1000),('Tarali','MH',73.86,17.52,'Tarali',2029,1500),('Saidongar, Karjat','MH',73.44,19.0,'',2029,3000)]:
        o=dict(n=n+' pumped storage',s=s,r=r,x=x,y=y,h=0.,a=a,st=1,q='cea',t=PS,mw=mw,ty=None);O.append(o)
    new('Medigadda (Lakshmi) Barrage','TS',80.0892,18.7038,'Godavari',0,0,2019,'The first barrage of the Kaleshwaram lift irrigation project',0,q='medi')
    return O
S={'ssd':['Sardar Sarovar Dam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Sardar_Sarovar_Dam'],'kgd':['Kishanganga dam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Kishanganga_Hydroelectric_Project'],'kol':['Koldam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Koldam_Dam'],'kwa':['Karcham Wangtoo dam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Karcham_Wangtoo_Hydroelectric_Plant'],'kot':['Koteshwar Dam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Koteshwar_Dam'],'pur':['Purulia pumped storage: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Purulia_Pumped_Storage_Power_Station'],'doy':['Doyang project: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Doyang_Hydro_Electric_Project'],'chm':['Chamera dams: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Chamera_Dam'],'ran':['Ranganadi Dam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Ranganadi_Dam'],'bhk':['Bhakra Dam: Wikipedia, with India-WRIS','https://en.wikipedia.org/wiki/Bhakra_Dam'],'vya':['Vyasi dam: Mongabay, May 2022, with India-WRIS','https://india.mongabay.com/2022/05/as-lohari-village-is-submerged-for-a-dam-homes-farms-and-memories-are-drowned/'],'baj':['Bajoli Holi project: Renewable Energy World, July 2022, with India-WRIS','https://www.renewableenergyworld.com/hydro-industry-news/180-mw-bajoli-holi-hydro-project-commissioned-in-himachal-pradesh-india/'],'bic':['Kameng power station: Press Information Bureau, November 2022, with India-WRIS','https://www.pib.gov.in/PressReleasePage.aspx?PRID=1877233'],'par':['Pare project: Central Electricity Regulatory Commission, 2020, with India-WRIS','https://cercind.gov.in/2020/orders/149-GT-2018.pdf'],'pb2':['Parbati II project: NHPC, April 2025, with India-WRIS','https://www.nhpcindia.com/welcome/news_detail/142.html'],'sub':['Subansiri Lower: Press Information Bureau, December 2025, and Central Electricity Authority, November 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2207797'],'kbl':['Daudhan dam: Press Information Bureau, August 2026','https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc2026821966401.pdf'],
 'wris':['Rivers and dams: India-WRIS, Central Water Commission, about 2017','https://github.com/yashveeeeeeer/india-geodata'],'cea':['Hydro projects being built: Central Electricity Authority, 30 November 2026','https://cea.nic.in/reports/dashboardView?headingId=107&subHeadingId=1003&subSubHeadingId=10040&title=Hydro%20Electric%20Projects%20under%20Execution&lang=en'],
 'pola':['Polavaram: Swarajya, September 2026','https://swarajyamag.com/amp/story/news-brief/andhra-pradeshs-polavaram-project-crosses-90-per-cent-physical-progress-major-works-targeted-for-june-2027-completion'],'kenb':['Ken–Betwa link: Inventiva, December 2026','https://www.inventiva.co.in/stories/half-a-decade-to-ken-betwa-where-does-indias-first-water-linking-project-stand/'],'mega':['Large projects in India: Wikipedia, December 2026','https://en.wikipedia.org/wiki/List_of_megaprojects_in_India'],'jamr':['Jamrani dam: Press Information Bureau, October 2023','https://pib.gov.in/PressReleasePage.aspx?PRID=1970774'],'medi':['Lakshmi Barrage: Wikipedia','https://en.wikipedia.org/wiki/Medigadda_Barrage'],
 'pibd':['India’s dams: Press Information Bureau, May 2026','https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/may/doc2026515870801.pdf']}
if __name__=='__main__':
    O=load();print(len(O),C.Counter(o['st'] for o in O),'no year',sum(1 for o in O if not o['a'] and not o['st']),'no height',sum(1 for o in O if not o['h']))
    import random
    print([o['n'] for o in random.Random(2).sample(O,60)]);print([o['n'] for o in O if re.search(r'[()/_:]|\d|\bV\b',o['n'])][:90])

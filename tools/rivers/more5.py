# round 15: dams and tunnels that the lists leave out, read from the open map
import pickle,re,numpy as np
B='./rv/'
KEEP={'Nandur Madhyameshwar Dam','Ithai Barrage','Serlui B Dam','Tuirial Dam','Nangal Dam','Kota Barrage','Sri Komaravelli Mallanna Sagar','Pathrala Barrage','Phika Barrage','Fulbari Mahananda Barrage','Boothathankettu Dam','Barapole Dam','Yaragola Dam','Varaahi Dam','Powai Dam'}
DROP={'Tharaka Rama Thirtha Sagaram Reservoir Project','Sunkesula dam','Dharoi dam','Rani Ganda Dam','Amarlabanda Dam','chandak pazar talav','Lagadwadi Pazar Talav','Irrigation dam','Shahneher Barrage','Gajoldoba Barrage','Gomti River Weir','Vishala Dam'}
NEW={'Dowleshwaram barrage - Segment 1':'Dowleshwaram Barrage','Peddireed Palli Dam':'Peddireddipalli','Valmikinagar Gandak Barrage':'Gandak Barrage, Valmikinagar','Gaya ji rubber dam':'Gaya rubber dam','Badbhut barrage':'Bhadbhut Barrage','Talwara Barrage':'Shahneher Barrage, Talwara','Mayanur bridge-cum-barrage':'Mayanur Barrage','Melakkal bed dam':'Melakkal bed dam','Sripada Yellampalli project':'Sripada Yellampalli','Gazoldoba (Teesta) Barrage':'Teesta Barrage, Gajoldoba','Ram Ganga Barrage':'Ramganga Barrage','Singataluru Lift Irrigation Barrage':'Singatalur Barrage','Dhauliganga dam':'Dhauliganga','Narora Dam':'Narora Barrage','Guddemdoddi Balancing Reservoir Dam':'Guddemdoddi','Relampadu Balancing Reservoir Dam':'Relampadu','kapashi dam':'Kapashi','chharwa dam':'Chharwa','Gohiriapada dam':'Gohiriapada','Pariccha dam':'Pariccha','Manjira dam':'Manjira','Devdha dam':'Devdha','Pazhassi Dam':'Pazhassi Barrage','Parvati Barrage':'Parvathi (Sundilla) Barrage','Annaram Barrage':'Saraswathi (Annaram) Barrage'}
def dams(have):
    """have: list of dams already there (n,x,y). Returns the new ones"""
    M=pickle.load(open(B+'mapdam0.pkl','rb'));O=[];H=np.array([[o['x'],o['y']] for o in have])
    for o in M:
        k=o.get('km') or 0
        if o['n'] in DROP or not(k>=.25 or o['n'] in KEEP):continue
        n=NEW.get(o['n']) or re.sub(r'\s+Dam$','',o['n']);s=o['d'].split('-')[1].upper()
        O.append(dict(n=n,s=s,r='',x=o['x'],y=o['y'],h=0.,a=0,st=1 if o['t'].get('construction') or n=='Bhadbhut Barrage' else 0,q='osm',t='',mw=0,ty=None,km=round(k,1) if k>=.25 else 0))
    return O
VL=None
def near(lo,la):
    global VL
    if VL is None:
        V=pickle.load(open(B+'vp.pkl','rb'));VL=(V['tv_name'].tolist(),V['x'].to_numpy(),V['y'].to_numpy())
    d=np.hypot((VL[1]-lo)*np.cos(np.radians(la)),VL[2]-la);return VL[0][int(d.argmin())]
def vil(s):
    s=re.sub(r'\s+',' ',s).strip()
    s=re.sub(r'\s+(Hill Forest|Forest Block|Dansong Forest|Forest|Khasmahal|R\.F\.|D\.I\.F\.|Vill\.|Ryt|Kh\.|Range)$','',s);s=re.sub(r' Alias .*$','',s,flags=re.I);s=re.sub(r'^W\.\s*','West ',s);s=re.sub(r'\s*\((R|T|D|CT|RV|M|NP).*?\)','',s)
    return s.strip()
def tunnels():
    T=pickle.load(open(B+'tall.pkl','rb'));O=[]
    for t in T:
        n=t['n'];w=t.get('w') or '';note=t['t'];lo,la=t['lo'],t['la'];st,y,b=t['st'],t['y'],t['b'];km=t['km'];q=t['q']
        if n=='Lalsot tunnel':continue                       # its length could not be confirmed
        if t['src']=='map' and t['k']==1 and abs(lo-73.283)<.003 and abs(la-19.0032)<.003:continue   # the Matheran hill railway, marked as one long tunnel by mistake
        if t['src']=='map' and t['k']==1 and abs(lo-73.3324)<.0002 and abs(la-18.8509)<.0002:continue   # the second track of the tunnel beside it
        if t['src']=='map':
            q='osm'
            if 'tunnel no 05' in n or n.startswith('Tunnel 2, Rishikesh') and km<1:n='Rail tunnel';t['near']=near(lo,la)
            if n=='Tunnel 17, d-hp-bilaspur':n='Tunnel 17, near Bilaspur';w=''
            if n=='Tunnel 21, d-mh-raigad':n='Tunnel 21, Mumbai–Pune line'
            if n=='Eastern Freeway, Mumbai tunnel':n='Eastern Freeway tunnel, Mumbai';t['near']=None
            if n=='Sela tunnel':n='Sela Tunnel, the shorter one';w='';note='The shorter of two tunnels under the Sela Pass'
            if n=='Aryankavu Railway tunnel':n='Aryankavu tunnel'
            if n=='Peerah chanderkot tunnel':n='Peerah–Chanderkot tunnel'
            if n=='Rail tunnel' and t.get('near')=='Barog':n='Barog tunnel';t['near']=None
            if n.startswith('Dwarka Expressway'):
                n='Dwarka Expressway–Vasant Kunj tunnel';st=2;note='Six lanes in two tubes, partly under the Ridge forest. The Union Cabinet approved it on 1 July 2026';q='dwar'
            n=re.sub(r'^(.+?) tunnel \(T-\d+A?\)$',r'\1 tunnel',n)
            if t.get('near'):n=n+' near '+vil(t['near'])
            if w and w.split(',')[0] not in n and not note:note='On the '+w if re.search(r'line|Railway|corridor|Expressway|road|highway|Road|Freeway',w) else 'On '+w
        if n in('Ramling tunnel','Bogada tunnel','T-24, Udhampur–Chak Rakhwal','T-26, Chak Rakhwal–Katra','Zhobo tunnel','Bhanwar Tonk tunnel'):q='rail'
        if n=='Orange Gate–Marine Drive tunnel':km=6.51;note='Under south Mumbai. Digging began in January 2026'
        if n=='Goregaon–Mulund tunnel':b=-1;note='Two tubes under the Sanjay Gandhi National Park. Two machines are digging'
        if n=='Hooghly metro tunnel, Kolkata':q='hoog'
        if n=='Devprayag–Janasu tunnel':note='On the Rishikesh to Karnaprayag line. It has been dug through; the line is not open yet'
        if n=='Srisailam Left Bank Canal tunnel':km=43.9
        O.append(dict(n=n,k=t['k'],lo=lo,la=la,d=t['d'],km=km,st=st,y=y or 0,b=-1 if b is None else b,t=note or '',q=q,tb=t.get('tb') or 0,cv=t.get('cv'),pf=t.get('pf')))
    return O
S={'osm':['Marked on the open map: OpenStreetMap, through Overture Maps, December 2026','https://www.openstreetmap.org/'],'dem':['Heights of the land: AWS Terrain Tiles','https://registry.opendata.aws/terrain-tiles/'],
 'dwar':['Dwarka tunnel: Press Information Bureau, 1 July 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2279818'],'hoog':['Kolkata metro under the Hooghly: Wikipedia','https://en.wikipedia.org/wiki/East_West_Metro_Tunnel'],
 'reg3':['Dams by state: National Register of Large Dams 2023, Ministry of Jal Shakti','https://www.pib.gov.in/PressReleasePage.aspx?PRID=1989133']}
if __name__=='__main__':
    X=dams([dict(x=0,y=0)]);print(len(X),[(o['n'],o['s'],o['km'],o['st']) for o in X]);T=tunnels();print(len(T));print([o['n'] for o in T if o['q']=='osm'][:400:7]);print([o for o in T if o['n'].startswith('Rail tunnel near') and 'Rishikesh' in o['t']][:4])

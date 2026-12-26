# are two candidates the same person?  compares names in their different spellings
import re,difflib,importlib.util
B='.'
exec(open('../tools/results/nm.py').read().split('\n',2)[0]);exec('n=lambda s:re.sub(r"[^a-z]","",str(s).lower())')
exec('\n'.join(open('../tools/results/nm.py').read().split('\n')[3:]))      # norm, lev
DIR={'north':'N','uttar':'N','uttara':'N','south':'S','dakshin':'S','dakshina':'S','east':'E','purba':'E','purva':'E','poorv':'E','west':'W','paschim':'W','pashchim':'W','central':'C','madhya':'C','i':'1','ii':'2','iii':'3','iv':'4','v':'5','1':'1','2':'2','3':'3','4':'4','5':'5','rural':'R','gramin':'R','grameen':'R','gramya':'R','cantt':'K','cantonment':'K','contonment':'K','sadar':'D','n':'N','s':'S','e':'E','w':'W'}
ALI={'calcutta':'kolkata','madras':'chennai','bombay':'mumbai','malda':'maldaha','kutch':'kachchh','bulsar':'valsad','kaira':'kheda','broach':'bharuch','contai':'kanthi','vishnupur':'bishnupur','nowrangpur':'nabarangpur','baroda':'vadodara','jullundur':'jalandhar','calicut':'kozhikode','cannanore':'kannur','tellicherry':'thalassery','badagara':'vadakara','palghat':'palakkad','trichur':'thrissur','alwaye':'aluva','parur':'paravur','sherthalai':'cherthala','sherthala':'cherthala','alleppey':'alappuzha','alleppy':'alappuzha','quilon':'kollam','trivandrum':'thiruvananthapuram','cochin':'kochi','changanacherry':'changanassery','bandra':'vandre','gauhati':'guwahati','nowgong':'nagaon','berhampore':'baharampur','burdwan':'bardhaman','serampore':'sreerampur','chandernagore':'chandannagar','tollygunge':'tollyganj','cuddapah':'kadapa','tuticorin':'thoothukkudi','sholapur':'solapur','poona':'pune','nasik':'nashik','chinsurah':'chunchura','monghyr':'munger','asafnagar':'asifnagar','udumalpet':'udumalaipettai','chepauk':'chepauk','cooch':'koch','uluberiya':'uluberia','tiruchirapalli':'tiruchirappalli','trichy':'tiruchirappalli','kabitirtha':'kabitirtha'}
def key(s):
    s=re.sub(r'[a-z]+',lambda m:ALI.get(m[0],m[0]),str(s).lower())
    s=re.sub(r'\(?\s*\b(s\.?\s?c\.?|s\.?\s?t\.?|gen)\s*\)','',str(s).lower());t=[x for x in re.split(r'[^a-z0-9]+',s) if x];d=set();b=[]
    for i,x in enumerate(t):
        if x in DIR and i>0:d.add(DIR[x])
        elif x in('north','south','east','west','uttar','dakshin','purba','paschim') and len(t)>1:d.add(DIR[x])
        elif x in('city','town','urban','the','dr'):pass
        else:b.append(x)
    j=''.join(b)
    for a,q in(('north','N'),('south','S'),('east','E'),('west','W')):       # "surateast"
        if j.endswith(a) and len(j)>len(a)+3:j=j[:-len(a)];d.add(q)
    return j,frozenset(d)
def same(a,b):
    (x,p),(y,q)=key(a),key(b)
    if not x or not y or p!=q:return 0
    if x==y:return 1
    if norm(x)==norm(y) and min(len(x),len(y))>3 and difflib.SequenceMatcher(None,x,y).ratio()>.5:return .97
    r=difflib.SequenceMatcher(None,x,y).ratio();l=lev(x,y)
    if x[0]==y[0] and (l<=1 and min(len(x),len(y))>4 or l<=2 and min(len(x),len(y))>7):return .9
    if (x.startswith(y) or y.startswith(x)) and min(len(x),len(y))>=6 and r>.72:return .86
    return 0
if __name__=='__main__':
    for a,b in(('Amritsar East','Amritsar West'),('Salem (West)','Salem-I'),('Aizawl North-Iii','Aizawl North Ii'),('Bhokardan','Bhokerdan'),('Dahod(St)','Dohad'),('Kapu','Kaup'),('Ambedkar Nagar','Dr. Ambedkar Nagar'),('Nerela','Narela'),('Karawal Nagar','Qarawal Nagar'),('Kullu','Kulu'),('Mungra Badshahpur','Machhlishahar'),('Dibrugarh','Sibsagar'),('Hajo-Sualkuchi','Hajo'),('Eidgah','Idgah'),('Krishnaraja','Krishnarajanagara'),('Madurai North','Madurai East'),('Minapur','Dinapur'),('Karur','Arur')):print(a,'|',b,same(a,b))

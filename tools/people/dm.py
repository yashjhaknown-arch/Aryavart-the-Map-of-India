# names of our 752 districts <-> names in the survey tables
import json,re,collections,unicodedata
from rapidfuzz import fuzz
W='';B='work/more/'
T=json.load(open(W+'data/local.json'));OUR={}
for o in T['objects'].values():
    for g in o['geometries']:
        p=g.get('properties') or {};i=p.get('i') or g.get('id')
        if i and str(i).startswith('d-'):OUR[i]=p.get('n')
SK={'andamanandnicobarislands':'an','andhrapradesh':'ap','arunachalpradesh':'ar','assam':'as','bihar':'br','chandigarh':'ch','chhattisgarh':'cg','dadraandnagarhavelianddamananddiu':'dn','dnhanddd':'dn','goa':'ga','gujarat':'gj','haryana':'hr','himachalpradesh':'hp','jammuandkashmir':'jk','jharkhand':'jh','karnataka':'ka','kerala':'kl','ladakh':'la','lakshadweep':'ld','madhyapradesh':'mp','maharashtra':'mh','manipur':'mn','meghalaya':'ml','mizoram':'mz','nagaland':'nl','nctofdelhi':'dl','delhi':'dl','odisha':'od','puducherry':'py','punjab':'pb','rajasthan':'rj','sikkim':'sk','tamilnadu':'tn','telangana':'ts','tripura':'tr','uttarpradesh':'up','uttarakhand':'uk','westbengal':'wb','india':'in','jammuandkashmirut':'jk'}
k=lambda s:re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',s.replace('ﬀ','ff')).encode('ascii','ignore').decode().lower().replace('&','and').replace('district',''))
def st(s):return SK.get(k(s))
AL={'ysr':'ysrkadapa','ysrkadapa':'ysrkadapa','pashchimchamparan':'westchamparan','purbichamparan':'eastchamparan','kachchh':'kutch','baleshwar':'balasore','sonepur':'subarnapur','sasnagar':'sahibzadaajitsinghnagar','sasnagarmohali':'sahibzadaajitsinghnagar','kheri':'lakhimpurkheri','uttarbastarkanker':'kanker','dakshinbastardantewada':'dantewada','karimganj':'sribhumi','ahmadnagar':'ahilyanagar','ahmednagar':'ahilyanagar','korea':'koriya','koreakoriya':'koriya','barddhaman':'purbabardhaman','allahabad':'prayagraj','faizabad':'ayodhya','jyotibaphulenagar':'amroha','mahamayanagar':'hathras','kanshiramnagar':'kasganj','santravidasnagar':'bhadohi','santravidasnagarbhadohi':'bhadohi','hoshangabad':'narmadapuram','aurangabadmh':'chhatrapatisambhajinagar','osmanabad':'dharashiv','gurgaon':'gurugram','mewat':'nuh','bangalore':'bengaluruurban','bangalorerural':'bengalururural','belgaum':'belagavi','bellary':'ballari','bijapurka':'vijayapura','gulbarga':'kalaburagi','mysore':'mysuru','shimoga':'shivamogga','tumkur':'tumakuru','chikmagalur':'chikkamagaluru','firozpur':'ferozepur','muktsar':'srimuktsarsahib','kancheepuram':'kancheepuram','thethanilgiris':'nilgiris','thenilgiris':'nilgiris','warangalurban':'hanumakonda','warangalrural':'warangal','kochbihar':'coochbehar','maldah':'malda','puruliya':'purulia','haora':'howrah','hugli':'hooghly','darjiling':'darjeeling','dinajpuruttar':'uttardinajpur','dinjapuruttar':'uttardinajpur','dinajpurdakshin':'dakshindinajpur','dantewada':'dantewada','kabeerdham':'kabirdham','eastnimar':'khandwa','westnimar':'khargone','ribhoi':'ribhoi','lawngtlai':'lawngtlai','leh':'leh','lehladakh':'leh','bandipore':'bandipora','baramula':'baramulla','badgam':'budgam','rajauri':'rajouri','shupiyan':'shopian','punch':'poonch','lahulandspiti':'lahaulandspiti','subarnapur':'subarnapur','debagarh':'deogarh','anugul':'angul','bauda':'boudh','jagatsinghapur':'jagatsinghpur','jajapur':'jajpur','kendujhar':'keonjhar','khordha':'khordha','nabarangapur':'nabarangpur','kodarma':'koderma','pakaur':'pakur','purbisinghbhum':'eastsinghbhum','pashchimisinghbhum':'westsinghbhum','saraikelakharsawan':'seraikelakharsawan','hardwar':'haridwar','garhwal':'paurigarhwal','purnia':'purnia','kaimurbhabua':'kaimur','monghyr':'munger','banaskantha':'banaskantha','panchmahals':'panchmahal','thedangs':'dang','dangs':'dang','mahesana':'mehsana','dohad':'dahod','ngudalgiri':'udalguri','sivasagar':'sivasagar','dimahasao':'dimahasao','nicobar':'nicobar','northandmiddleandaman':'northandmiddleandaman','mumbai':'mumbaicity','raigarh':'raigarh','bid':'beed','buldana':'buldhana','gondiya':'gondia','ganganagar':'sriganganagar','dhaulpur':'dholpur','jalor':'jalore','jhunjhunun':'jhunjhunu','chittaurgarh':'chittorgarh'}
def match(L,over={},verb=1):
    """L = [(state key, name)] -> {(state,name):our id}"""
    M={};free=dict(OUR);bys=collections.defaultdict(dict)
    for i,n in OUR.items():bys[i.split('-')[1]][i]=n
    def forms(n):
        a=[k(re.sub(r'\(.*?\)','',n))]+[k(x) for x in re.findall(r'\((.*?)\)',n)]+[k(n)]
        return {x for x in a if x}|{AL[x] for x in a if x in AL}
    todo=[]
    for s,n in L:
        o=over.get((s,n))
        if o is not None:
            M[s,n]=o or None;continue
        f=forms(n);h=[i for i,m in bys[s].items() if forms(m)&f]
        if len(h)==1:M[s,n]=h[0]
        else:todo.append((s,n))
    used=set(filter(None,M.values()))
    for s,n in todo:
        if not forms(n):print(' empty name',s,repr(n));continue
        f=forms(n);c=sorted(((max(fuzz.ratio(a,b) for a in f for b in forms(m)),i) for i,m in bys[s].items() if i not in used),reverse=True)
        if c and c[0][0]>=82 and (len(c)<2 or c[0][0]-c[1][0]>4):
            M[s,n]=c[0][1];used.add(c[0][1])
            if verb:print(' ~',s,n,'=',OUR[c[0][1]],round(c[0][0]))
        else:
            M[s,n]=None
            if verb:print(' ?',s,n,[(round(a),OUR[b]) for a,b in c[:3]])
    return M
if __name__=='__main__':
    import csv
    print(len(OUR));N=sorted({(st(r['state']),r['district']) for r in csv.DictReader(open(B+'nfhs6d/data/all_india_nfhs6_district.csv'))})
    M=match(N);u=set(M.values());print('NFHS-6 without a match:',[a for a in N if not M[a]]);print('ours without a figure:',[(i,OUR[i]) for i in OUR if i not in u])

# the same list by hand: English words that stand for a Hindi name, and what the name should be
import sys,re,json,glob,collections
from multiprocessing import Pool
B='./';sys.path.insert(0,B);sys.argv=['x',B]
from nmq import head
S=set('''ache agriculture airfield airy argument ashes atone avid aware awash back bait bake bane bang banish bare barge bark barrel bath bathe beach beauty beer bend bile bind binder bitter blank bless blinder board boat bond book bore both bridge bright brim bring bullet butter cable call camp canal cancer cash cattle chain change charity chat chatter chop circle civil community company complex contest contractor convent corner court cover crash cross crystal cutting daring dash data date dated dead death debit decent declared deed deep deer department depend descendant devious dial digit dispensary division doll draw driver drop duck dummy dune duplicate dynasty edge election eleven empty enclave engineering enquiry entry erode estate exchange expire extension extra fact factory family farm fate fault ferry fifteen file fill filling fire fish five focus foggy fool forest form fort found foundation four fruity full fuse game garage garden gate girl glass gold golden gorge grade gram green ground group guest hair half hall hammer handkerchief hang happy harsh hate hawk head health heroine hide high hill hind hinge hire hole holy home honey hope hospital hostel house housing human hurting immaculate industrial inner innocent jail joker joyful judge junction jungle kill killing king kiss kite labour lace lake lame lamp lash last late lather lazily left legal lemon library light line link listed liver lobe lock lone long loon lord lore love lower loyal lunge mafia maid mail main maker male mango manual market marry mash mast mate mean medical meet mega memorial mental menu mercy merry mesh mile mill minder mine minor miss missing mission mode model modem mole money mood moon moral more most moth mother mount mouth municipal murmur museum must nail name national naval navel nine noon nose nomination none notification novel null number nursing office ogre okay operative oriental other outpost page paid pail pain painter palace pale paper part party paste peer pencil perpetual phase pile pill pilot pine pipe pipeline pistachio pistol plantation plate plot plus pole police pool poor port post posture potter pound power press price prince project pull pulse punch punish pure push queen rage railway rain raise raising range rank ransom rate rave raven raver ravish ravisher ready region registrar regular rein rejection rejoice relax reserve rest rice ring rising river roach road rocky rode room rout route royal rubber running rural sadder sage said sail saint sake sale salmon salt salvation same sand sane savage save saver scar school science seal seat second secondary sector seed seek seven seventy shake shaker shaky shale share sheet shift shine shiny shoal show sigh sight sign signal silk silky sill simple sing singe sire siren site skill slam smile soar society soda soft sole solid some sore sounder sour sourish south spillway spinning spring square stadium stand star starch state station statue store stream street suit summer sunrise super sure surgeon surname survey swam swarm sweet switch system tailor take tale tamer tank tape teller temple tennis tension terse text thing three tiger tile tinkle tiny toll tome total tour tourist tower town traffic training treasury tree tribal trophy tube twinkle uncomplete unfaithful unique university unknow unknown unopposed unreserve unreserved upper vacancy vacant vacher vanish vegetable venture view village villager violet vote wade wake ward warehouse warn water wave welcome welfare west winner with woman women word wrong year zone'''.split())
def per(o,out):
    if isinstance(o,list):
        if len(o)>=3 and isinstance(o[1],str) and isinstance(o[2],(int,float)) and (isinstance(o[0],str) and len(o[0])<7 or isinstance(o[0],int) and 1990<o[0]<2030):out.append(o[1])
        for x in o:
            if isinstance(x,(list,dict)):per(x,out)
    elif isinstance(o,dict):
        for x in o.values():
            if isinstance(x,(list,dict)):per(x,out)
def f(p):
    c=collections.Counter()
    for i,J in head(p):
        out=[];per(J,out)
        for n in out:
            if any(w in S for w in re.findall(r'[a-z]{3,}',n.lower())):c[(p[18:-5],n)]+=1
    return c
if __name__=='__main__':
    T=collections.Counter()
    with Pool(4) as q:
        for c in q.imap_unordered(f,sorted(glob.glob('./site/d/*.json'))):T+=c
    by=collections.Counter();ex=collections.defaultdict(list)
    for (p,n),k in T.items():
        for w in set(re.findall(r'[a-z]{3,}',n.lower()))&S:by[w]+=k;ex[w].append(n)
    print(len(T),sum(T.values()))
    for w,k in by.most_common():print(w,k,'|',' ; '.join(ex[w][:3])[:110])

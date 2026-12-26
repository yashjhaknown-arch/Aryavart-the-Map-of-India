# reads voter totals by seat from Telugu newspaper pages: letters and spellings
import re,html,glob,json,sys,difflib,collections,os
o=json.load(open('seats_dump.json'));r=json.load(open('./site/data/rolls.json'))
T=dict(zip('కఖగఘఙచఛజఝఞటఠడఢణతథదధనపఫబభమయరఱలళవశషసహ',['k','kh','g','gh','n','ch','ch','j','jh','n','t','th','d','dh','n','t','th','d','dh','n','p','ph','b','bh','m','y','r','r','l','l','v','s','sh','s','h']))
V=dict(zip('ాిీుూృెేైొోౌ',['a','i','i','u','u','ru','e','e','ai','o','o','au']));I=dict(zip('అఆఇఈఉఊఎఏఐఒఓఔ',['a','a','i','i','u','u','e','e','ai','o','o','au']))
def tr(s):
    out=[];s=s.replace('\u200c','').replace('\u200d','')
    for i,c in enumerate(s):
        if c in T:
            n=s[i+1] if i+1<len(s) else '';out.append(T[c]+('' if n in V or n=='్' else 'a'))
        elif c in V:out.append(V[c])
        elif c in I:out.append(I[c])
        elif c=='ం':out.append('n')
        elif c=='్' or c=='ః':pass
        else:out.append(c.lower())
    return ''.join(out)
def nz(s):
    s=re.sub(r'\((sc|st)\)','',s.lower());s=re.sub(r'[^a-z]','',s)
    for a,b in(('chh','c'),('ch','c'),('sh','s'),('th','t'),('dh','d'),('ph','p'),('bh','b'),('kh','k'),('gh','g'),('jh','j'),('w','v'),('ee','i'),('oo','u'),('aa','a'),('z','j'),('m','n'),('ie','i'),('y','i')):s=s.replace(a,b)
    return re.sub(r'(.)\1+',r'\1',s)
EXTRA={'ap':{'Srungavarapukota':['ఎస్‌.కోట','ఎస్.కోట','శృంగవరపుకోట'],'Visakhapatnam East':['విశాఖ తూర్పు','తూర్పు','విశాఖపట్నం తూర్పు'],'Visakhapatnam South':['విశాఖ దక్షిణ','దక్షిణ'],'Visakhapatnam North':['విశాఖ ఉత్తర','ఉత్తర'],'Visakhapatnam West':['విశాఖ పశ్చిమ','పశ్చిమ']}}
def lines(p):
    s=open(p,encoding='utf8',errors='ignore').read()
    s=re.sub(r'<(script|style|nav|header|footer|aside)\b[\s\S]*?</\1>',' ',s);s=re.sub(r'</(tr|p|h[1-6]|li|table|div)>|<br\s*/?>','\n',s);s=re.sub(r'</t[dh]>',' | ',s)
    seen=set()
    for q in html.unescape(re.sub(r'<[^>]+>',' ',s)).split('\n'):
        q=re.sub(r'\s+',' ',q).strip()
        if q and q not in seen:seen.add(q);yield q
F=sorted(glob.glob('dl10/aj/a*.html')+glob.glob('dl10/aj/t*.html'))+[ 'dl10/ee/v6.html','dl10/ee/pr.html','dl10/ee/nal.html']
F+=sorted({'dl10/ee/art/'+re.sub(r'\W+','_',(l if l.startswith('http') else 'https://www.sakshi.com'+l))[-60:]+'.html' for k,d,l,t,b in json.load(open('dl10/ee/found.json'))})
H=[]   # (value, context words, file)
for p in F:
    if not os.path.exists(p):continue
    for q in lines(p):
        for m in re.finditer(r'(?<![\d,\.])(\d{1,2}[,\.]\s?\d{2}[,\.]?\s?\d{3}|\d{6})(?![\d])',q):
            v=int(re.sub(r'\D','',m.group(1)))
            if 110000<=v<=560000:H.append((v,q[max(0,m.start()-110):m.start()],q[m.end():m.end()+40],p.split('/')[-1][-34:-5]))
def sc(names,ctx):
    w=[x for x in re.split(r'[\s\-–,:;|()\.]+',ctx) if x and not re.match(r'^[\d,\.]+$',x)];b=0
    for n in names:
        for k in(1,2,3):
            for i in range(len(w)-k+1):
                g=nz(tr(' '.join(w[i:i+k])))
                if len(g)<3:continue
                for cut in(g,g[:len(n)+1]):   # case endings: ...lo, ...ni
                    s=difflib.SequenceMatcher(None,n,cut).ratio()
                    if s>b:b=s
    return b
def run(st):
    x=r['s'][st];k=x['k'];q=len(k);N=x['n'] if isinstance(x['n'],list) else list(range(1,x['n']+1));A={a['i']:a for a in o['ac']};R={}
    for j,n in enumerate(N):
        a=A[f'{st}-{n}'];pre=x['v'][j*q+k.index(1)];dr=x['v'][j*q+k.index(2)];names=[nz(a['n'])]+[nz(tr(y)) for y in EXTRA.get(st,{}).get(a['n'],[])]
        C=collections.defaultdict(list)
        for v,c,e,f in H:
            if .985*dr<=v<=1.085*dr and v!=pre:
                s=sc(names,c[-70:])
                if s>=.66:C[v].append((round(s,2),f))
        R[n]=(a['n'],pre,dr,{v:sorted(z,reverse=True) for v,z in C.items()})
    return R
if __name__=='__main__':
    for st in sys.argv[1:]:
        R=run(st);miss=[]
        for n,(a,pre,dr,C) in R.items():
            z=sorted(C.items(),key=lambda t:(-max(s for s,f in t[1]),-len(t[1])))
            if not z:miss.append((n,a,dr))
            print(n,a,pre,dr,' || '.join('%d x%.3f [%s]'%(v,v/dr,'; '.join('%s %s'%(s,f) for s,f in y[:2])) for v,y in z[:4]))
        print('MISSING',len(miss),miss)

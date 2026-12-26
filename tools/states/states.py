# every assembly seat (and the Lok Sabha seats without an assembly) -> its state at each stop, 1950 to today
import json,sys,collections
B='./';sys.path.insert(0,B)
import stt50
S50=stt50.seats()
STOP=['1950','1953','1956','1960','1961','1963','1966','1972','1975','1987','2000','2014','2019','now']
I={y:i for i,y in enumerate(STOP)}
def later(i,c,n,d):
    s=i.split('-')[0];v=[c]*len(STOP)
    def frm(y,x):
        for k in range(I[y],len(STOP)):v[k]=x
    # 1 Oct 1953 Andhra out of Madras, Bellary to Mysore. 1 Jul 1954 Bilaspur to Himachal Pradesh (shown from 1956)
    if c=='MA' and (s in('ap','ts') or n=='Tiruttani'):frm('1953','AN')
    if c=='MA' and d in('Ballari','Vijayanagar'):frm('1953','MY')
    if s=='wb' and c=='FR':frm('1953','WB')   # Chandernagore: handed over in May 1950
    # 1 Nov 1956
    if s in('ap','ts') or n=='Tiruttani':frm('1956','AP')
    if s in('mh','gj'):frm('1956','BO')
    if s=='ka':frm('1956','MY')
    if s=='kl':frm('1956','KL')
    if s=='tn' and n!='Tiruttani':frm('1956','MA')
    if s in('mp','cg'):frm('1956','CP')
    if s=='rj':frm('1956','RJ')
    if s in('pb','hr'):frm('1956','PU')
    if s=='hp':frm('1956','HP' if c in('HP','BI') else 'PU')
    if s=='wb':frm('1956','WB')
    if s=='py':frm('1956','PY')          # French until 1 Nov 1954
    # 1 May 1960 Bombay; 1 Apr 1960 Tiruttani back to Madras
    if s=='gj':frm('1960','GJ')
    if s=='mh':frm('1960','MH')
    if n=='Tiruttani':frm('1960','MA')
    if s=='ga':frm('1961','GA')
    if s=='nl':frm('1963','NL')
    if s=='pb':frm('1966','PU')
    if s=='hr':frm('1966','HR')
    if s=='hp':frm('1966','HP')
    if s=='ml':frm('1972','ML')
    if s=='mz':frm('1972','MZ')
    if s=='ar':frm('1972','AR')
    if s=='sk':frm('1975','SK')
    if s=='cg':frm('2000','CG')
    if s=='uk':frm('2000','UK')
    if s=='jh':frm('2000','JH')
    if s=='ts':frm('2014','TS')
    return v
V={i:later(i,*x) for i,x in S50.items()}
n=len(STOP);X=lambda *p:sum(([c]*(k) for c,k in p),[])
def tl(**k):
    v=[None]*n;cur=None
    for i,y in enumerate(STOP):
        cur=k.get('y'+y,cur);v[i]=cur
    return v
V['an-ls-1']=['AI']*n
V['ch-ls-1']=tl(y1950='PU',y1966='CH')
V['dn-ls-1']=tl(y1950='PT',y1961='GA',y1987='DD',ynow='DN')
V['dn-ls-2']=tl(y1950='PT',y1961='DN')
V['ld-ls-1']=tl(y1950='MA',y1956='LK')
V['la-ls-1']=tl(y1950='JK',y2019='LA')
if __name__=='__main__':
    for k in range(n):
        c=collections.Counter(v[k] for v in V.values());print(STOP[k],len(c),dict(c))
    P=collections.Counter(tuple(v) for v in V.values());print(len(P))
    # neighbours at each stop, by shared arcs
    t=json.load(open(B+'re13/data/seats.json'));ac=t['objects']['ac']['geometries'];pc=t['objects']['pc']['geometries']
    from shapely.geometry import shape,Point
    use=collections.defaultdict(set)
    def arcs(a):
        for x in a:
            if isinstance(x,list):yield from arcs(x)
            else:yield x if x>=0 else ~x
    U=[g for g in ac]+[g for g in pc if g['properties']['i'].split('-')[0] in('ch','la','dn')]
    for g in U:
        for a in arcs(g['arcs']):use[a].add(g['properties']['i'])
    # the tiny neighbours by water or not sharing arcs are not needed
    N=[collections.defaultdict(int) for _ in range(n)]
    for a,s in use.items():
        s=list(s)
        for i in range(len(s)):
            for j in range(i):
                for k in range(n):
                    x,y=V[s[i]][k],V[s[j]][k]
                    if x!=y:N[k][tuple(sorted((x,y)))]+=1
    A=collections.defaultdict(set)
    for k in range(n):
        for (x,y),c in N[k].items():A[x].add(y);A[y].add(x)
    for e,l in (('CH',('HP',)),('AI',()),('LK',('KL',)),('PY',('MA',)),('FR',('MA','WB')),('GA',('GJ',)),('PT',('BO','SA')),('DD',('GJ','GA','DN','MH')),('DN',('GJ','MH')),('SK',('WB',)),('LA',('HP','JK'))):
        for x in l:A[e].add(x);A[x].add(e)
    ent=sorted({x for v in V.values() for x in v})
    print(len(ent),'states over time; most neighbours',sorted(((len(A[e]),e) for e in ent),reverse=True)[:8])
    json.dump({'stop':STOP,'V':V,'adj':{e:sorted(A[e]) for e in ent}},open('out13.json','w'))

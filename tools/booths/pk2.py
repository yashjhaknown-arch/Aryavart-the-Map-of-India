# b/<state><yy>.bin: first the dots of the whole state, then one block for each seat; what is where goes to raw/_ix<yy>_<state>.json
import pickle,json,glob,os,sys,re,math,collections,zlib,gzip,difflib,numpy as np
sys.path.insert(0,'work/booth');import names;from tr import name;from sc import SC
B='work/booth/';OUT='./b/';J=json.load(open(B+'site.json'));AP=json.load(open(B+'acpoly.json'))
LSOF={i:i.split('-')[0]+'-ls-'+str(c) for i,n,c,d,_ in AP};NEED=collections.defaultdict(set);[NEED[v].add(k) for k,v in LSOF.items()]
PC={'Bharatiya Janata Party':'BJP','Indian National Congress':'INC','All India Trinamool Congress':'AITC','Samajwadi Party':'SP','Bahujan Samaj Party':'BSP','Independent':'IND','Yuvajana Sramika Rythu Congress Party':'YSRCP','Dravida Munnetra Kazhagam':'DMK','Telugu Desam Party':'TDP','Communist Party of India (Marxist)':'CPM','Biju Janata Dal':'BJD','Shiv Sena':'SHS','All India Anna Dravida Munnetra Kazhagam':'ADMK','Janata Dal (United)':'JD(U)','Rashtriya Janata Dal':'RJD','Nationalist Congress Party':'NCP','Aam Aadmi Party':'AAAP','Shiv Sena (Uddhav Balasaheb Thackeray)':'SHSUBT','Telangana Rashtra Samithi':'TRS','Bharat Rashtra Samithi':'TRS','Communist Party of India':'CPI','Janata Dal (Secular)':'JD(S)','Nationalist Congress Party (Sharadchandra Pawar)':'NCPSP','Naam Tamilar Katchi':'NTK','Vanchit Bahujan Aaghadi':'VBA','Shiromani Akali Dal':'SAD','Jharkhand Mukti Morcha':'JMM','Pattali Makkal Katchi':'PMK','Indian Union Muslim League':'IUML','Janasena Party':'JnP','Lok Jan Shakti Party':'LJP','Lok Janshakti Party (Ram Vilas)':'LJPRV','Asom Gana Parishad':'AGP','All India Majlis-E-Ittehadul Muslimeen':'AIMIM','Communist Party of India (Marxist-Leninist) (Liberation)':'CPI(ML)(L)','Rashtriya Lok Dal':'RLD','Desiya Murpokku Dravida Kazhagam':'DMDK','All India United Democratic Front':'AIUDF','Apna Dal (Soneylal)':'ADAL','Vikassheel Insaan Party':'VIP','Viduthalai Chiruthaigal Katchi':'VCK','Revolutionary Socialist Party':'RSP','Rashtriya Loktantrik Party':'RLP','Bharat Adivasi Party':'BAP','Bodoland Peoples Front':'BOPF','All Jharkhand Students Union':'AJSU','Nationalist Democratic Progressive Party':'NDPP',"National People's Party":'NPP',"United People's Party Liberal":'UPPL','Kerala Congress (M)':'KEC(M)','Kerala Congress':'KEC','Aazad Samaj Party (Kanshi Ram)':'ASPKR',"Naga People's Front":'NPF','Suheldev Bharatiya Samaj Party':'SBSP','All India Forward Bloc':'AIFB','Voice of the People Party':'VPP','Marumalarchi Dravida Munnetra Kazhagam':'MDMK','Indian National Lok Dal':'INLD','Mizo National Front':'MNF','Sikkim Krantikari Morcha':'SKM','United Democratic Party':'UDP','Jammu & Kashmir National Conference':'JKN','Sikkim Democratic Front':'SDF','All India N.R. Congress':'AINRC',"Zoram People's Movement":'ZPM','Jammu & Kashmir Peoples Democratic Party':'JKPDP','Tamil Maanila Congress (Moopanar)':'TMC(M)'}
sys.path.insert(0,'work/b14');import off,cv
for a in list(cv.FULL)+list(cv.EX):PC.setdefault(cv.party(a),'AAAP' if a=='AAP' else a)
for a in cv.INV:PC.setdefault(cv.INV[a],a)
PC.update({'National Peoples Party':'NPP','Rashtriya Lok Samta Party':'BLSP','Hindustani Awam Morcha (Secular)':'HAMS','Rashtriya Lok Morcha':'RSHTLKM','Nishad Party':'NINSHAD','Nirbal Indian Shoshit Hamara Aam Dal':'NINSHAD','Jharkhand Vikas Morcha Prajatantrik':'JVM','Jharkhand Vikas Morcha (Prajatantrik)':'JVM','Swabhimani Paksha':'SWP','Bahujan Vikas Aaghadi':'BVA','Assam Jatiya Parishad':'AJP','Jannayak Janta Party':'JNJP','Bhartiya Tribal Party':'BTP','Bharatiya Tribal Party':'BTP','Apna Dal (Kamerawadi)':'AD(K)','Rashtriya Samaj Paksha':'RSPS','Loktantrik Janata Dal':'LJD'})
PC['National People\'s Party']='NPP'
PC['']=''# the row of all other candidates has no party
sx=lambda v:v if isinstance(v,str) else '';KEY=sys.argv[1];Y=int(KEY[:4]);VS=KEY.endswith('v');yy=('v' if VS else '')+str(Y)[2:]
R=math.pi/180;sc=1000/((97.6-68)*R);y0=math.log(math.tan(math.pi/4+37.3*R/2))
def proj(x,y):return (x-68)*R*sc,(y0-np.log(np.tan(np.pi/4+y*R/2)))*sc
cn=lambda s:re.sub(r'[^a-z]','',re.sub(r'\b(dr|shri|smt|adv|prof|sri|km|kumari|alias|urf)\b','',s.lower()))
def sim(a,b):a,b=cn(a),cn(b);return 1 if a==b else difflib.SequenceMatcher(None,a,b).ratio()
def vi(a):# whole numbers of any size, small ones in one byte
    o=bytearray()
    for n in a:
        n=int(n)
        while n>127:o.append(n&127|128);n>>=7
        o.append(n)
    return bytes(o)
gz=lambda b:gzip.compress(b,9,mtime=0)
os.makedirs(OUT,exist_ok=True);T=collections.Counter()
for st in sys.argv[2].split(','):
    f=B+f'raw/{st}{KEY}l.pkl'
    if not os.path.exists(f):continue
    S=pickle.load(open(f,'rb'));tot=st in('mz','sk','tr') and (Y==2024 or st=='sk') and all(len(x['b'])<40 and np.median(x['v'].sum(1))>2500 for x in S)
    LT=collections.defaultdict(collections.Counter);got=collections.defaultdict(set);seg=[];D=[]
    if tot and len(S)==1:# seat totals that came as one list
        x=S[0];S=[dict(n=name(sx(b[2]))[0] or name(sx(b[1]))[0] or 'Seat '+sx(b[0]),c=x['c'],b=[(None,)*3+b[3:]],v=x['v'][j:j+1],x=x['x'][j:j+1],y=x['y'][j:j+1],s=x['s'][j:j+1],ac=None,pc=x['pc']) for j,b in enumerate(x['b'])]
    if tot and st=='sk':# their names, though spelled in another way, belong to one seat each
        nn=lambda s:re.sub(r'[^a-z]','',s.lower());AN=[(i,n) for i,n,*_ in AP if i.startswith('sk-') and i!='sk-32'];P=sorted(((difflib.SequenceMatcher(None,nn(x['n']),nn(n)).ratio(),q,i) for q,x in enumerate(S) if not x['ac'] for i,n in AN),reverse=True);uq=set();ui=set()
        for r,q,i in P:
            if q in uq or i in ui or r<.6:continue
            uq.add(q);ui.add(i);S[q]['ac']=i
            if r<.85:print('   ',S[q]['n'],'→',dict(AN)[i],round(r,2))
    for x in S:
        v=x['v'].astype(np.int64);n=len(v);t=v.sum(1);share=v.sum(0)/max(1,v.sum());sm=share<.02
        med=np.median(t[t>0]) if (t>0).any() else 0
        no=np.array([sx(b[0]) for b in x['b']])
        bad=np.zeros(n,bool) if tot else (t>1800)|((v[:,sm].sum(1)>.4*np.maximum(1,t))&((v[:,sm]>20).sum(1)>=4))|np.array([not re.search(r'\d',s) for s in no])
        if not tot and v.shape[1]>3:# the numbers printed over the columns, read as if they were votes
            q=np.where(v>0,v-np.arange(v.shape[1]),-99);hd=np.zeros(n,bool);nz=(v>0).sum(1)
            for c in range(-1,8):hd|=(nz>=4)&((q==c).sum(1)>=.8*nz)
            T['column numbers']+=int((hd&~bad).sum());bad|=hd
        emp=~bad&(t==0);T['misread']+=int(bad.sum());T['no votes']+=int(emp.sum());ok=~bad&~emp
        if not ok.any() or VS and bad.mean()>.3:continue # sums of whole counting rounds, no booths
        i=np.where(ok)[0];v=v[i];x['b']=[x['b'][j] for j in i];X=x['x'][i];Yy=x['y'][i];s=x['s'][i].astype(int);t=t[i];n=len(i)
        pc=x['pc'] or (x['ac'] and LSOF[x['ac']])
        for (c,p),q in zip(x['c'],v.sum(0)):LT[pc][(sx(c),sx(p))]+=int(q)
        got[pc].add(x['ac'] or x['n'])
        o=np.argsort(-v.sum(0),kind='stable');o=[k for k in o if v[:,k].any() or sx(x['c'][k][0])]
        v=v[:,o];C=[(re.sub(r'\s+',' ',sx(x['c'][k][0])).strip(),sx(x['c'][k][1]) or ('' if sx(x['c'][k][0])=='Other candidates' else 'Independent')) for k in o]
        nm=[name(sx(b[1]) or sx(b[2])) for b in x['b']];ind=sum(a[1] for a in nm);T['names']+=sum(bool(a[0]) for a in nm);T['by rule']+=ind
        px,py=proj(np.where(s>0,X,80),np.where(s>0,Yy,20));px=np.where(s>0,px,np.nan);py=np.where(s>0,py,np.nan)
        kind=np.array([0,1,2,3,2,3])[s]# 0 no place, 1 official or school point, 2 found by its name, 3 estimated
        T.update({f'k{a}':int(b) for a,b in zip(*np.unique(kind,return_counts=True))});T['booths']+=n;T['votes']+=int(v.sum())
        seg.append(dict(x=x,C=C,v=v,nm=nm,ind=ind,px=px,py=py,k=kind,pc=pc,t=t,n=n,left=int(bad.sum())+int(emp.sum())))
    if not seg:continue
    seg.sort(key=lambda g:(int(g['x']['ac'].split('-')[1]) if g['x']['ac'] else 999,g['x']['n']))
    ax=np.concatenate([g['px'] for g in seg]);ay=np.concatenate([g['py'] for g in seg])
    has=not tot and np.isfinite(ax).any();bb=[float(np.nanmin(ax)),float(np.nanmin(ay)),float(np.nanmax(ax)),float(np.nanmax(ay))] if has else [0,0,0,0]
    pi={};pt=[]
    def pid(p):
        p0=p;p=names.full(p)
        if p not in pi:pi[p]=len(pt);pt.append([PC.get(p) or PC.get(p0) or (p0 if p0!=p else ''),p])
        return pi[p]
    blocks=[];ent=[]
    for g in seg:
        v=g['v'];w=v.argmax(1);srt=np.sort(v,1);mg=(srt[:,-1]-(srt[:,-2] if v.shape[1]>1 else 0))/g['t'];lp=np.array([pid(g['C'][k][1]) for k in range(v.shape[1])])
        g['lead']=np.minimum(lp[w],255);g['mg']=np.round(mg*100).astype(int)
        hx=[None if not math.isfinite(a) else round(a*100) for a in g['px']];hy=[None if not math.isfinite(a) else round(a*100) for a in g['py']]
        H=dict(c=[[a,int(b)] for (a,_),b in zip(g['C'],lp)],b=[sx(b[0]) for b in g['x']['b']],x=hx,y=hy,k=''.join(map(str,g['k'])),n=g['n'])
        if any(a[0] for a in g['nm']):H['m']=[a[0] for a in g['nm']]
        if g['ind']:H['r']=1
        h=json.dumps(H,ensure_ascii=False,separators=(',',':')).encode();b=gz(len(h).to_bytes(4,'little')+h+vi(v.T.ravel()));blocks.append(b)
        ac=g['x']['ac'];nm=g['x']['n'];nm=re.sub(r'\s*\((SC|ST)\)\s*$','',nm.split('|')[0]).strip()
        ent.append([int(ac.split('-')[1]) if ac and ac.split('-')[0]==st else ac or 0,nm if not ac else '',int(g['pc'].split('-')[-1]) if g['pc'] and g['pc'].split('-')[0]==st else g['pc'] or 0,g['n'],int(v.sum()),g['left'],len(b),int(lp[v.sum(0).argmax()]),int((w==v.sum(0).argmax()).sum())])
    dots=b''
    if has:
        q=lambda a,lo,hi:np.where(np.isfinite(a),np.round((a-lo)/max(1e-9,hi-lo)*65534),65535).astype('<u2');x=q(ax,bb[0],bb[2]);y=q(ay,bb[1],bb[3]);k=np.concatenate([g['k'] for g in seg])
        dots=gz((x&255).astype('u1').tobytes()+(x>>8).astype('u1').tobytes()+(y&255).astype('u1').tobytes()+(y>>8).astype('u1').tobytes()+np.concatenate([g['lead'] for g in seg]).astype('u1').tobytes()+(np.concatenate([g['mg'] for g in seg])|((k==3)*128)).astype('u1').tobytes())
    open(OUT+f'{st}{yy}.bin','wb').write(dots+b''.join(blocks))
    # how much of the official count these sheets hold
    LL={}
    if VS:
        for gi,g in enumerate(seg):
            ac=g['x']['ac'];nn=int(ac.split('-')[1]) if ac else int((g['x']['n'].split('|')+['0'])[1]);au=st in('ts','ap') and Y<2018 and (cv.STN['ap'],Y,290,'0') in off.AE;o=off.AE.get((cv.STN['ap'] if au else cv.STN[st],Y,nn+(119 if au and st=='ap' else 0),'0'));ac=ac or f'x{gi}'
            if not o:continue
            q=g['v'].sum(0);r=[]
            for c in o[:3]:
                j=[k for k in range(len(g['C'])) if cn(g['C'][k][0])==cn(cv.nice(c[0]))] or [max(range(len(g['C'])),key=lambda k:sim(c[0],g['C'][k][0]))];r.append((int(max(q[k] for k in j)),c[2]))
            LL[ac]=[round(100*sum(x[0] for x in r)/max(1,sum(x[1] for x in r)),1),r,0]
    else:
        for pc,C in LT.items():
            e=[e for e in J['ls'].get(pc or '',[]) if e[0]==Y and e[1]==0]
            if not e and pc and pc.split('-')[-1].isdigit():
                o=off.GE.get((cv.STN.get(st),Y,int(pc.split('-')[-1]),'0'))
                if o:e=[[Y,0,0,0,[[c[0],c[1],c[2]] for c in o[:3]]]]
            if not e:continue
            h=of=0;r=[]
            for a in e[0][4][:3]:
                b=max(C,key=lambda z:(sim(a[0],z[0])>.7,(PC.get(z[1])==a[1])*.3+sim(a[0],z[0])));r.append((C[b],a[2]));h+=C[b];of+=a[2]
            LL[pc]=[round(100*h/of,1),[[q[0],q[1]] for q in r],len(NEED[pc]-got[pc]) if not(st=='as' and Y<2024 or st=='jk' and Y<2022) else 0]
    WL=collections.Counter(int(i) for g in seg for i in g['lead']) if not tot else {};kk=collections.Counter(int(i) for g in seg for i in g['k']);json.dump(dict(w=sorted(([a,b] for a,b in WL.items()),key=lambda x:-x[1]),k=[kk[i] for i in range(4)],m=sum(bool(a[0]) for g in seg for a in g['nm']),h=sum(1 for g in seg if g['ind']),t=int(tot),bb=[round(a,4) for a in bb],d=len(dots),p=pt,s=ent,l=LL),open(B+f'raw/_ix{yy}_{st}.json','w'),ensure_ascii=False)
    # for the picture of the whole country
    np.savez_compressed(B+f'raw/_px{yy}_{st}.npz',x=ax,y=ay,p=np.concatenate([[pt[i][0] for i in g['lead']] for g in seg]).astype('U12'))
print(Y,sys.argv[2][:8],dict(T))

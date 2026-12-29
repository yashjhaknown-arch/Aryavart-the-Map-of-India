# search files: every village and town, former seat names, words in the names of polling places -> data/find/
import pickle,pandas as pd,numpy as np,sys,re,collections,json,math,os,shutil
sys.path.insert(0,'code');import bk
B='work/';R=bk.R;O=R+'data/find/';shutil.rmtree(O,ignore_errors=True);os.makedirs(O+'b')
def bone(t):
    t=re.sub('[^a-z]','',t.lower());t=t.replace('ck','k');t=re.sub('ph|f','p',t);t=re.sub('ch+','C',t);t=re.sub('c|q','k',t).replace('C','c').replace('x','ks').replace('z','j').replace('w','v');t=re.sub('[aeiouhy]','',t);t=re.sub('v$','',t);t=re.sub('n(?=[pbm])','m',t);return re.sub(r'(.)\1+',r'\1',t)
def even(t):
    t=re.sub('[^a-z]','',t.lower()).replace('ck','k').replace('aya','ai').replace('ow','au').replace('ee','i').replace('oo','u').replace('h','').replace('w','v');return re.sub(r'(.)\1+',r'\1',t)
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:np.log(np.tan(np.pi/4+y*rad/2));y0=my(37.3)
P=pd.read_pickle('places.pkl');xy=pickle.load(open('pos.pkl','rb'));pt=pickle.load(open(B+'out/pt.pkl','rb'))
X=np.nan_to_num((xy[:,0]-68)*rad*sc*10);Y=np.nan_to_num((y0-my(xy[:,1].astype(float)))*sc*10);seat=[int(pt[t][0][0].split('-')[-1]) if t in pt and pt[t][0][0][:2]==d[:2] else 0 for t,d in zip(P.tv,P.d)]
print('places without a seat',sum(1 for s,d in zip(seat,P.d) if not s),collections.Counter(d[:2] for s,d in zip(seat,P.d) if not s).most_common(8))
S=collections.defaultdict(list);seen=set();k0=0;TV=P.tv.tolist()
for n,d,ix,t,p,x,y,s in zip(P.n,P.d,P.ix,P.t,P.p,X,Y,seat):
    if (tv:=TV[k0]) in seen and t:k0+=1;continue
    seen.add(tv);k0+=1
    q=n if len(n)<60 else n[:58]
    b=set();w=re.split(r'[\s\-/(),.]+',n.lower());b.add(bone(n)[:3])
    # a second word of a name can be looked for as well (Ganj Basoda), but not the common endings
    for z in w[1:]:
        if len(z)>4 and z not in COMMON if (COMMON:={'khurd','kalan','buzurg','buzurag','kala','nagar','pura','khas','chak','block','forest','village','gaon','para','must','mustakil','ahatmali','ehatmali','bujurg','tola','rural','urban','patti','north','south','east','west','part','census','town','district','jungle','jangal','khalsa','upper','lower','colony','tanda','thanda','palle','halli','bangar','khadar','mafi','jagir','kham','raiyatwari','dumala','chhota','bara','badi','chhoti','kothi','estate','garden'}) else False:b.add(bone(z)[:3])
    for k in b:
        if k:S[k].append((p,q,d,ix,2 if t else 1,int(round(x)),int(round(y)),s))
# former seats: names that no seat of the state carries today
hs=pickle.load(open('api1.pkl','rb'))[2];J=json.load(open(R+'data/seats.json'))['objects'];nowN=collections.defaultdict(set)
for l in('ac','pc'):
    for g in J[l]['geometries']:nowN[l,g['properties']['i'][:2]].add(even(re.sub(r'\(.*?\)','',g['properties']['n'])))
old={}
for r in hs:
    if r[12]=='none found' or not r[11]:continue
    lv='ac' if r[1]=='assembly' else 'pc';to=r[11].split()[0]
    for nm in[r[7]]+(r[8].split('; ') if r[8] else []):
        e=even(re.sub(r'\(.*?\)','',nm))
        if len(e)<3 or e in nowN[lv,to[:2]]:continue
        k=(lv,to[:2],e);v=old.get(k)
        if v is None or r[5]>v[3]:old[k]=(nm,r[0],min(r[4],v[2]) if v else r[4],r[5],to)
        else:old[k]=v[:2]+(min(v[2],r[4]),)+v[3:]
print('former seat names',len(old))
for(lv,st,e),v in old.items():S[bone(v[0])[:3]].append((9e9 if lv=='pc' else 8e9,v[0],None,0,3 if lv=='pc' else 4,v[2],v[3],v[4]))
by=collections.defaultdict(list)
for k,L in S.items():by[k[:2]].extend((k,x) for x in L)
def out(f,L):
    L=sorted({(x[1],x[2],x[3]):x for x in L}.values(),key=lambda x:-x[0]);D=sorted({x[2] for x in L if x[2]});di={d:i for i,d in enumerate(D)}
    o={'d':D,'n':'|'.join(x[1].replace('|','/') for x in L),'k':''.join(str(x[4]) for x in L),'w':[di.get(x[2],-1) if x[2] else x[7] for x in L],'i':[x[3] for x in L],'p':[int(round(x[0]/100)) if x[0]<8e9 else 0 for x in L],'x':[x[5] for x in L],'y':[x[6] for x in L],'s':[x[7] if x[2] else 0 for x in L]}
    s=json.dumps(o,ensure_ascii=False,separators=(',',':'));open(O+f+'.json','w',encoding='utf-8').write(s);return len(s)
split=[];sz=[]
for k,L in by.items():
    if len(L)<=6000 or len(k)<2:sz.append((out(k,[x for _,x in L]),k))
    else:
        split.append(k);sub=collections.defaultdict(list)
        for a,x in L:sub[a].append(x)
        sz.append((out(k,sorted((x for _,x in L),key=lambda x:-x[0])[:500]+sub.get(k,[])),k))
        for a,l in sub.items():
            if a!=k:sz.append((out(a,l),a))
print('files',len(sz),'MB',sum(a for a,_ in sz)/1e6,'largest',sorted(sz)[-5:])
# words of polling places in the lists of 2024 and 2019
T=collections.defaultdict(lambda:collections.defaultdict(set))
for y in('24','19'):
    for s,i,ac,e,b in bk.segs(y):
        h,_=bk.head(b)
        if h.get('m') and ac:
            for v in h['m']:
                if v:
                    for t in set(re.findall('[a-z]{4,}',v.lower())):T[t][ac[:2]].add(int(ac[3:]))
W=collections.defaultdict(dict)
for t,v in T.items():
    if sum(map(len,v.values()))<=300:W[t[:2]][t]=';'.join(s+'.'.join(map(str,sorted(a))) for s,a in sorted(v.items()))
common=sorted(t for t,v in T.items() if sum(map(len,v.values()))>300)
z=[]
for k,v in W.items():s=json.dumps(v,separators=(',',':'));open(O+f'b/{k}.json','w').write(s);z.append(len(s))
json.dump({'s':sorted(split),'k':sorted(k for _,k in sz),'b':sorted(W),'c':common},open(O+'index.json','w'),separators=(',',':'));print('booth words',len(W),sum(z)/1e6,max(z),len(common))

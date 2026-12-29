import json,glob,numpy as np,collections,re,os,sys
from PIL import Image
B='work/booth/';R='./'
a=open(R+'app.js',encoding='utf-8').read();COL=dict(re.findall(r"'?([\w()]+)'?:'(#[0-9a-f]{6})'",re.search(r'const COL=\{(.*?)\};',a)[1]+','+re.search(r'const MORE=\{(.*?)\}',open(R+'booth.js',encoding='utf-8').read())[1]))
def won(yy,r):# the winner of the seat had fewer votes in the booths found than another candidate: his place among them
    return [sum(x[0]>r[0][0] for x in r[1:])] if yy[0]=='v' and len(r)>1 and r[0][0]<r[1][0] else []
for yy in sys.argv[1:]:
    I={};low=[];ex=[];lead=collections.Counter();K=2;W,H=1000*K,1090*K;cnt=collections.defaultdict(lambda:np.zeros(W*H,np.uint32));nseg=0
    for f in sorted(glob.glob(B+f'raw/_ix{yy}_*.json')):
        st=f[-7:-5];d=json.load(open(f));I[st]=d;nseg+=len(d['s'])
        for k,(pct,r,miss) in d['l'].items():
            if pct<95 and not miss:low.append((k,pct))
            if any(x>1.012*y for x,y in r[:2]):ex.append((k,r))
        z=np.load(B+f'raw/_px{yy}_{st}.npz');x,y,p=z['x'],z['y'],z['p']
        if d['t']:continue
        lead.update(p.tolist());ok=np.isfinite(x)
        for q in set(p.tolist()):
            m=ok&(p==q);i=np.clip((y[m]*K).astype(int),0,H-1)*W+np.clip((x[m]*K).astype(int),0,W-1);np.add.at(cnt[q if q in COL else ''],i,1)
    ks=sorted(cnt,key=lambda k:-int(cnt[k].sum()));M=np.stack([cnt[k] for k in ks]);best=M.argmax(0);any_=M.sum(0)>0;px=np.where(any_,best+1,0).reshape(H,W).astype(np.uint8)
    for dy,dx in((0,1),(1,0),(1,1)):# a booth is a little wider than one point
        s=np.zeros_like(px);s[dy:,dx:]=px[:H-dy,:W-dx];px=np.where(px==0,s,px)
    pal=[0,0,0]+[int((COL.get(k) or '#9aa5a4')[i:i+2],16) for k in ks for i in(1,3,5)];im=Image.fromarray(px,'P');im.putpalette(pal);im.info['transparency']=0
    im.save(R+f'b/{yy}.png',optimize=True,transparency=0)
    print(yy,'states',len(I),'seats',nseg,'png',os.path.getsize(R+f'b/{yy}.png'),'lead',lead.most_common(12),'under 95:',len(low),sorted(low,key=lambda x:x[1])[:30],'too many',len(ex),ex[:6])
    o={st:{**{k:v for k,v in d.items() if k!='l'},'l':{k.split('-')[-1] if k.startswith(st) else k:[v[0],v[2],1 if any(x>1.012*y for x,y in v[1][:2]) else 0]+won(yy,v[1]) for k,v in d['l'].items()}} for st,d in I.items()}
    o['pic']=[[k,'#'+''.join('%02x'%c for c in pal[3+3*i:6+3*i])] for i,k in enumerate(ks)];s=json.dumps(o,ensure_ascii=False,separators=(',',':'));open(R+f'b/i{yy}.json','w').write(s);import gzip;print('index',len(s),len(gzip.compress(s.encode())))

# which elections there are, which states each has, and where they came from
SR=json.load(open('work/b14/srcs.json'));CAL=json.load(open('work/b14/cal.json'));E=[]
for f in glob.glob(R+'b/i*.json'):
    y=re.search(r'/i(v?\d\d)\.json',f)[1];J=json.load(open(f));E.append([y,{st:SR.get(y,{}).get(st,'s' if y in('24','19') else '?') for st in sorted(J) if st!='pic'}])
E.sort(key=lambda e:(e[0][0]=='v',-int(e[0].replace('v',''))));assert not any('?' in e[1].values() for e in E),E
json.dump(dict(e=E,c=CAL),open(R+'b/el.json','w'),separators=(',',':'));print('elections',[(e[0],len(e[1])) for e in E])

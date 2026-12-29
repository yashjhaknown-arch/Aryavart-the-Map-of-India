# Maharashtra 2024: every downloaded sheet gets a running number; typed and scanned apart → b14/f/mh24q (scans), mh24qt (typed), n75/mh_list.json
import json,re,os,glob,pymupdf
S='work/';pymupdf.TOOLS.mupdf_display_errors(False)
I=json.load(open(S+'n75/dl/mh/i.json'));T=str.maketrans('०१२३४५६७८९','0123456789');L=[];seen=set()
R={'pune':(195,215),'nagpur':(48,59),'palghar':(128,133),'nanded':(83,91),'hingoli':(92,94),'washim':(33,35)}
import hashlib
for u,(f,sz,h,ti,tx) in I.items():
    b=u.split('/')[-1]
    if 'chanda' in h and re.match(r'175[25]',b) or 'yavatmal' in h:continue
    p=S+'n75/dl/mh/'+f;m=hashlib.md5(open(p,'rb').read()).hexdigest()
    if m in seen:continue
    seen.add(m);d=next((k for k in R if k in h),None);n=None
    if d:
        x=[int(x) for x in re.findall(r'(?<!\d)(\d{1,3})(?!\d)',(ti+' '+tx).translate(T)) if R[d][0]<=int(x)<=R[d][1]];n=x[0] if len(set(x))==1 else None
    L.append([p,n,h,b,(ti or tx)[:60]])
for p in sorted(glob.glob(S+'n75/dl/mhx/*.pdf')):L.append([p,int(re.sub(r'\D','',os.path.basename(p))),'mhx','',''])
for k in('mh24q','mh24qt'):
    os.makedirs(S+f'b14/f/{k}',exist_ok=True)
    for x in os.listdir(S+f'b14/f/{k}'):os.remove(S+f'b14/f/{k}/{x}')
c={'typed':0,'scan':0}
for i,x in enumerate(L,1):
    with pymupdf.open(x[0]) as D:
        t=im=0
        for p in D:t+=len([w for w in p.get_text().split() if re.fullmatch(r'\d{1,5}',w)]);im+=any((q[2] or 0)*(q[3] or 0)>600000 for q in p.get_images())
        k='scan' if t<60*len(D) or im>=.5*len(D) else 'typed';x+=[k,len(D)]
    c[k]+=1;os.symlink(x[0],S+f'b14/f/mh24q{"t" if k=="typed" else ""}/{i}.pdf')
json.dump(L,open(S+'n75/mh_list.json','w'),ensure_ascii=False);print(len(L),c,'typed:',[(i,x[1],x[2][:12]) for i,x in enumerate(L,1) if x[5]=='typed'])

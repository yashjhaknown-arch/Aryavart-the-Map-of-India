# typed sheets and scanned ones apart: split_kind.py DLDIR KEY → b14/f/KEY (all) and b14/f/KEYs (scans only)
import sys,os,glob,pymupdf,re
S='work/';d,k=sys.argv[1:3];pymupdf.TOOLS.mupdf_display_errors(False)
a,b=S+f'b14/f/{k}/',S+f'b14/f/{k}s/'
for q in(a,b):
    os.makedirs(q,exist_ok=True)
    for x in os.listdir(q):
        if os.path.islink(q+x):os.remove(q+x)
c={'typed':[],'scan':[],'bad':[]}
for f in sorted(glob.glob(S+f'n75/dl/{d}/*.pdf'),key=lambda f:int(re.sub(r'\D','',os.path.basename(f)) or 0)):
    n=os.path.basename(f)
    try:
        with pymupdf.open(f) as D:
            t=[];im=0
            for p in D:
                w=p.get_text().split();num=[x for x in w if re.fullmatch(r'\d{1,5}',x)];t.append(len(num));im+=any((i[2] or 0)*(i[3] or 0)>600000 for i in p.get_images())
            kind='scan' if sum(t)<60*len(t) or im>=.5*len(t) else 'typed'
    except Exception as e:kind='bad'
    c[kind].append(n[:-4])
    if kind!='bad':
        os.symlink(f,a+n)
        if kind=='scan':os.symlink(f,b+n)
print(k,{x:len(y) for x,y in c.items()},'typed:',c['typed'][:40],'bad:',c['bad'])

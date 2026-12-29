# a district's file → one file per seat, by the headings that heads.py read: perseat.py KEY
import sys,pickle,pymupdf,os,shutil,collections
k=sys.argv[1];D='work/b14/f/'+k+'/';R=pickle.load(open(D+'heads.pkl','rb'));os.makedirs(D+'src',exist_ok=True);G=collections.defaultdict(list);L={}
for (f,n),b in sorted(R.items()):
    a=b[2] if b and b[0]>=83 else None;l=L.get(f)
    if a and (l is None or a in(l,l+1)):L[f]=a
    if L.get(f):G[L[f]].append((f,n))
for f in {f for f,_ in R}:
    if os.path.exists(D+f):shutil.move(D+f,D+'src/'+f)
for a,q in sorted(G.items()):
    o=pymupdf.open()
    for f,n in q:
        with pymupdf.open(D+'src/'+f) as d:o.insert_pdf(d,from_page=n,to_page=n)
    o.save(D+f'{a}.pdf')
print(k,len(G),'seats',{a:len(q) for a,q in sorted(G.items())})

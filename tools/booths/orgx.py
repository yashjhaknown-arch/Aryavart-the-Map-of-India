# an archive of Orgpedia → one file per assembly seat: orgx.py ZIP FOLDER
import zipfile,re,os,sys,collections
z=zipfile.ZipFile(sys.argv[1]);o='work/b14/f/'+sys.argv[2];os.makedirs(o,exist_ok=True);n=z.namelist();print(len(n),n[:3],collections.Counter(re.sub(r'\d+','#',x) for x in n).most_common(6));k=0
for x in n:
    m=re.search(r'\.ac(\d+)\.form20',x)
    if m and x.endswith('.zst'):open(f'{o}/{int(m[1])}.pdf','wb').write(z.read(x));k+=1
print(sys.argv[2],k)

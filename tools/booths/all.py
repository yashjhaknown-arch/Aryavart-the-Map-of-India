# all.py PHASE: places and packs of whole years, four at a time
import sys,glob,os,re,subprocess,collections
from concurrent.futures import ThreadPoolExecutor as P
B='work/booth/';K=[os.path.basename(f)[:-4] for f in glob.glob(B+'raw/*.pkl') if re.fullmatch(r'[a-z]{2}20\d\dv?',os.path.basename(f)[:-4])]
size=lambda k:os.path.getsize(B+f'raw/{k}.pkl')
def run(cmd):
    r=subprocess.run(cmd,cwd=B,capture_output=True,text=True);open(B+'all.log','a').write(' '.join(cmd[1:])+' | '+(r.stdout.strip().split('\n')[-1][:300] if r.returncode==0 else 'FAILED '+r.stderr[-600:])+'\n');return r.returncode
def phase(ks,prog):
    ks=sorted(ks,key=lambda k:-size(k))
    with P(4) as p:return sum(p.map(lambda k:run(['python3',prog,k[2:],k[:2]]),ks))
for y in sys.argv[1:]:
    ks=[k for k in K if (k[2:]==y if y!='v' else k.endswith('v'))];print(y,len(ks),'failed',phase(ks,'l2.py'),phase(ks,'pk2.py'),flush=True)

# pack every election again (after a change of names or colours): allpk.py
import glob,re,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
B='work/booth/raw/';J=[]
have={re.search(r'/([a-z]{2})(v?)(\d\d)\.bin',f).groups() for f in glob.glob('./b/*.bin')}
for st,v,y in sorted(have):J.append((f'20{y}{v}',st))
def go(j):
    r=subprocess.run(['python3','work/booth/pk2.py',*j],capture_output=True,text=True);return j,r.returncode,(r.stderr or r.stdout)[-200:]
with ThreadPoolExecutor(3) as ex:R=list(ex.map(go,J))
print(len(R),'packed; failed:',[x for x in R if x[1]][:5])

# the seats below a share of the official result: weak.py KEY [share]
import sys,re
k=sys.argv[1];lo=float(sys.argv[2]) if len(sys.argv)>2 else .94;o=[]
for l in open(f'work/b14/mt_{k}.log'):
    if l.startswith('=='):print(l.strip()[:110])
    m=re.match(r'\s+(\d+) (.*?) ([\d.]+) \[',l)
    if m and not lo<=float(m[3])<=1.02:o.append((float(m[3]),int(m[1])))
    if 'nothing' in l:print(l.strip()[:80])
print(len(o),sorted(o))

import json,re,csv,collections
B='work/more/wd/'
def wt(f):return json.load(open(B+f+'.json'))['parse']['wikitext']
def clean(s):
    s=re.sub(r'<ref[^>]*/>','',s);s=re.sub(r'<ref.*?</ref>','',s,flags=re.S);s=re.sub(r'<!--.*?-->','',s,flags=re.S);s=re.sub(r'\[\[(?:File|Image):[^\]]*\]\]','',s);s=re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]',r'\1',s);s=re.sub(r'\[\[([^\]]*)\]\]',r'\1',s);s=re.sub(r"'''?|<br\s*/?>|&nbsp;",' ',s);s=re.sub(r'\{\{(?:nowrap|small|tooltip)\|([^|}]*)[^}]*\}\}',r'\1',s,flags=re.I);return re.sub(r'\s+',' ',s).strip()
def rows(t):
    for b in re.split(r'\n\|-[^\n]*',t):
        c=re.split(r'\n[|!]\s*|\s*\|\|\s*',b);yield [x for x in c]
# tiger reserves
t=wt('tigw');t=t[t.find('List of tiger reserves'):];t=t[:t.find('\n|}')];T=[]
for r in rows(t):
    m=re.search(r'\{\{coord\|([^}]*)\}\}',' '.join(r),re.I)
    if not m:continue
    p=[x for x in m.group(1).split('|')];q=[];
    for x in p:
        if ':' in x or '=' in x:break
        q.append(x)
    i=next(i for i,x in enumerate(q) if x in 'NS');d=lambda a:sum(float(v)/60**k for k,v in enumerate(a));lat=d(q[:i]);lon=d(q[i+1:-1] if q[-1] in 'EW' else q[i+1:])
    c=[clean(x) for x in r if x.strip()];T.append((c[0],c[1],c[3],round(lat,3),round(lon,3),c[-4:]))
print(len(T));print(T[:3],T[-4:]);print([x for x in T if not(6<x[3]<37 and 68<x[4]<98)])
# world heritage
t=wt('whsw');a=t.find('{|class="wikitable');W=[]
for r in rows(t[a:t.find('\n|}',a)]):
    r=[clean(re.sub(r'^\s*scope="row"\s*\|','',x)) for x in r];r=[x for x in r if x]
    if len(r)>=4:W.append(r)
print(len(W));print([ (x[0],x[1:4]) for x in W[:3]],[ (x[0],x[1:4]) for x in W[-3:]])
C=collections.defaultdict(list)
for x in csv.DictReader(open(B+'whs.csv')):
    m=re.match(r'Point\(([\d.]+) ([\d.]+)\)',x['c'])
    if m:C[re.match(r'\d+',x['id']).group(0)].append((float(m.group(1)),float(m.group(2)),x['iLabel'],x['id']))
for x in W:
    n=next((re.match(r'\s*(\d+)',y).group(1) for y in x[2:] if re.match(r'\s*\d+(bis|ter)?\s*;',y)),None)
    if n not in C:print('no place',x[0],n,x[1:4])
# institutes
t=wt('iitw');a=t.find('! Institute');I=[]
for r in rows(t[a:t.find('\n|}',a)]):
    r=[clean(x) for x in r];r=[x for x in r if x]
    if len(r)>=5:I.append(r)
print(len(I),collections.Counter(r[4] for r in I).most_common(30));print(I[:2])

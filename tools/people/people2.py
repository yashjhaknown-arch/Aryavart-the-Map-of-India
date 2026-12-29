import json,re,sys,csv,subprocess,collections,os,gzip
M='work/more/';sys.path.insert(0,'tools/people');import dm
D=json.load(open(M+'people.json'));Q=json.load(open(M+'peopleq.json'));f=lambda v:float(re.sub(r'[^\d.\-]','',v)) if v and re.search(r'\d',v) else None
K=['pv','pv0','w10','w100','m10','m100','sch','sch0','wn','wn0','mn','mn0','wp','wp0','ib','ib0','st','st0','uw','uw0','ins','bs','bs0','bp','bp0','cm','cm0','ba','ba0','hl','hl0','tm','tm0','tob','alc']
H={'w10':'Women (15-49) with 10+ years schooling (%)','m10':'Men (15-49) with 10+ years schooling (%)','sch':'Female population age 6+ who ever attended school (%)','wn':'Women who ever used the internet (%)','mn':'Men who ever used the internet (%)','wp':'Women with own mobile phone (%)','ib':'Institutional births (%)','fv':'Child fully vaccinated (card or recall) (%)','st':'Children under 5 stunted (%)','uw':'Children under 5 underweight (%)','ins':'HH member covered by health insurance/scheme (%)','bs':'Raised blood sugar (>140 mg/dl) - women (%)','bsm':'Raised blood sugar (>140 mg/dl) - men (%)','bp':'Elevated blood pressure or on medication - women (%)','cm':'Women 20-24 married before age 18 (%)','ba':'Women with own bank/savings account (%)','tm':'Women 15-19 already mothers/pregnant (%)','tob':'Men who use any tobacco (%)','alc':'Men who consume alcohol (%)','tfr':'Total fertility rate (children per woman)','imr':'Infant mortality rate (per 1000)','san':'Households using improved sanitation facility (%)','fu':'Households using clean fuel for cooking (%)','el':'Households with electricity (%)'}
R=collections.defaultdict(lambda:collections.defaultdict(lambda:[None]*4));IV={v:k for k,v in H.items()}
for r in csv.DictReader(open(M+'nfhs6/dashboard/data/nfhs_full.csv')):
    if r['area']!='Total' or r['harmonized_indicator'] not in IV:continue
    c=dm.st(r['state'])
    if c:R[c][IV[r['harmonized_indicator']]][int(r['round'][-1])-3]=f(r['value'])
t=subprocess.run(['pdftotext','-layout','-f','352','-l','352',M+'mpi/mpi.pdf','-'],capture_output=True,text=True).stdout;PV={}
for l in t.splitlines():
    m=re.match(r'\s*([A-Z][A-Za-z&,\s]+?)\s+(\d+\.\d+)%\s+(\d+\.\d+)%',l)
    if m:
        c=dm.st(m[1].replace('Dadra & Nagar Haveli & Daman & Diu','dnhanddd').replace('Dadra & Nagar Haveli and Daman & Diu','dnhanddd'))
        if c:PV[c]=[float(m[2]),float(m[3])]
        else:print('?',m[1])
print(len(PV),PV.get('in'),PV.get('br'),[k for k in R if k not in PV]);print({k:v for k,v in R['in'].items()});print({k:v for k,v in R['br'].items()});print(R['ap']['w10'],R['ts']['w10'],R['mn'].get('w10'),R['py'].get('w10'))
o={'k':K,'d':{i:[v.get(k) for k in K] for i,v in D.items()},'q':Q,'s':{c:{k:v for k,v in x.items() if any(q is not None for q in v)} for c,x in R.items()},'pv':PV}
for i,a in o['d'].items():
    while a and a[-1] is None:a.pop()
p='data/life.json';json.dump(o,open(p,'w'),separators=(',',':'));print(os.path.getsize(p),len(gzip.compress(open(p,'rb').read())))
import statistics
for k in('pv','w10','wn','ib','st','cm','ba','bs','ins'):
    v=sorted((x[K.index(k)],i) for i,x in o['d'].items() if len(x)>K.index(k) and x[K.index(k)] is not None and i not in Q);print(k,'lowest',v[:3],'highest',v[-3:])

# Lakshadweep and Daman & Diu, Lok Sabha 2009: one seat each, without segments → booth/raw/ld2009.pkl, dn2009.pkl
import sys,re,subprocess,glob,json,pickle,os
sys.path[:0]=['work/b14','work/ocr']
import numpy as np,off,cv,mt
B='work/'
def put(st,key,name,pc,of,V,b,bad):
    m,r=mt.match(V.sum(0),[c[2] for c in of]);inv={j:i for i,j in m.items()};o=sorted(range(len(of)),key=lambda j:-of[j][2]);print(st,key,len(b),'booths',[(of[j][0],int(V[:,inv[j]].sum()),of[j][2]) for j in o])
    W=V[:,[inv[j] for j in o]];S=[dict(n=name,c=[(cv.nice(of[j][0]),cv.party(of[j][1])) for j in o],b=[(str(n),x,None,None,None,None) for n,x in b],v=W.astype(np.int32),dup=0,bad=bad,t='x')];pickle.dump(S,open(B+f'booth/raw/{st}{key}.pkl','wb'),4)
    f=B+'booth/map2_b14.json';M=json.load(open(f));M[f'{key}|{st}|{name}']=dict(ac=None,pc=pc);json.dump(M,open(f,'w'))
t=subprocess.run(['pdftotext','-layout',glob.glob(B+'b14/f/small/*finalresultsheet*.pdf')[0],'-'],capture_output=True,text=True).stdout;R={};bad=0
for l in t.split('\n'):
    m=re.match(r'\s*(\d+)\s+([A-Z][A-Za-z ]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\b',l)
    if m:
        v=[int(m[i]) for i in(3,4,5,6)]
        if sum(v)==int(m[7]) and int(m[1])<90:R.setdefault(int(m[1]),(m[2].strip(),v))
        else:bad+=1;print('left out',l.strip()[:90])
of=[c for c in off.GE[('Lakshadweep',2009,1,'0')] if c[1]!='NOTA'];K=sorted(R);put('ld','2009','Lakshadweep','ld-ls-1',of,np.array([R[k][1] for k in K]),[(k,R[k][0]) for k in K],bad)
import sheets
_,d=sheets.one(glob.glob(B+'b14/f/small/*Affidavits_Form_20*.pdf')[0]);sheets.number(d);print(d['SH'],len(d['B']),'not proven',len(d['bad']),'pages',d['pages'],[b['ps'] for b in d['B']][-3:])
of=[c for c in off.GE[('Daman_&_Diu',2009,1,'0')] if c[1]!='NOTA'];put('dn','2009','Daman & Diu|Daman & Diu','dn-ls-1',of,np.array([b['v'] for b in d['B']]),[(b['ps'] or '',None) for b in d['B']],len(d['bad']))

# Daman & Diu, Lok Sabha 2009 and 2014, from ceodaman.nic.in/Form20.aspx (read by ocr/sheets.py dn09 dn14) → booth/raw/dn2009.pkl, dn2014.pkl
import sys,json,pickle
sys.path[:0]=['work/b14']
import numpy as np,off,cv,mt
src=open('work/b14/ut.py').read();B='work/'
exec(src[src.index('def put('):src.index("t=subprocess.run")])
for y in(2009,2014):
    d=pickle.load(open(B+f'b14/par_dn{str(y)[2:]}.pkl','rb'))[2];of=[c for c in off.GE[('Daman_&_Diu',y,1,'0')] if c[1]!='NOTA']
    put('dn',str(y),'Daman & Diu|Daman & Diu','dn-ls-1',of,np.array([b['v'] for b in d['B']]),[(b['ps'] or '',None) for b in d['B']],0)

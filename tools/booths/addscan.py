# single scanned sheets of an election whose other sheets carry text: addscan.py KEY number,number → into par_KEY.pkl
import sys;sys.path.insert(0,'work/ocr')
import sheets,pickle,pymupdf
pymupdf.TOOLS.mupdf_display_errors(False);k=sys.argv[1];p=sheets.B+f'par_{k}.pkl';P=pickle.load(open(p,'rb'))
for n in map(int,sys.argv[2].split(',')):
    f,d=sheets.one(sheets.B+f'f/{k}/{n}.pdf');sheets.twice(d);sheets.tail(d);sheets.number(d,n);old=len((P.get(n) or {}).get('B',[]));print(k,n,'was',old,'now',len(d['B']),'bad',len(d['bad']))
    if len(d['B'])>=old or '-f' in sys.argv:P[n]=d
pickle.dump(P,open(p,'wb'),4)

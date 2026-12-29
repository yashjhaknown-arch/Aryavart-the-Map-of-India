# sheets by counting rounds (booths side by side) → into par_KEY.pkl: rounds.py KEY n,n
import sys;sys.path.insert(0,'work/ocr')
import sheets,pickle,pymupdf
pymupdf.TOOLS.mupdf_display_errors(False);k=sys.argv[1];p=sheets.B+f'par_{k}.pkl';P=pickle.load(open(p,'rb'))
for n in map(int,sys.argv[2].split(',')):
    f,d=sheets.rounds(sheets.B+f'f/{k}/'+((P.get(n) or {}).get('f') or f'{n}.pdf'));sheets.number(d,n);old=len((P.get(n) or {}).get('B',[]));print(k,n,'was',old,'now',len(d['B']),'bad',len(d['bad']),'un',d['un'],'of',d['pages']);
    if d['B']:P[n]=d
pickle.dump(P,open(p,'wb'),4)

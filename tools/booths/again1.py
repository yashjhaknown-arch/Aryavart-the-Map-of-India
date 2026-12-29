# again1.py KEY seats…: read these sheets again (with the present reader), show old and new; -w writes
import sys,pickle,sheets,os,warnings;warnings.filterwarnings('ignore')
from multiprocessing import Pool
S='work/b14/'
if __name__=='__main__':
    w='-w' in sys.argv;A=[x for x in sys.argv[1:] if x!='-w'];K=A[0];src=K+'s' if os.path.isdir(S+f'f/{K}s') else K
    with Pool(3) as p:R=p.map(sheets.one,[S+f'f/{src}/{a}.pdf' for a in A[1:]],chunksize=1)
    P=pickle.load(open(S+f'par_{K}.pkl','rb'))
    for f,d in R:
        a=int(os.path.basename(f)[:-4]);e=sum(u['p']==v['p'] and u['v']==v['v'] and (u['t'] or 0)>25 for u,v in zip(d['B'],d['B'][1:]));sheets.number(d,a)
        print(a,'before',len(P[a]['B']),'now',len(d['B']),'bad',len(d['bad']),'equal neighbours',e)
        O=P[a]['B'];nd=len(O)-sum(u['p']==v['p'] and list(u['v'])==list(v['v']) and (u['t'] or 0)>25 for u,v in zip(O,O[1:]))
        if w and len(d['B'])>=nd-2:P[a]=d;print('   taken')
    if w:pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4)

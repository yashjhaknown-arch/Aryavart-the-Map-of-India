# Sopore and Uri carried each other's outline: the villages are changed over (once)
import pickle,pandas as pd
B='./'
M=pd.read_pickle(B+'out/w1.pkl')[['tv','x','y']].drop_duplicates('tv').set_index('tv');c=pickle.load(open(B+'out12/pt13.pkl','rb'));sw={'jk-7':'jk-9','jk-9':'jk-7'}
f=lambda:M.x.reindex([k for k,l in c.items() if any(a=='jk-7' for a,_ in l)]).mean()
if f()<74.3:
    for k,l in list(c.items()):
        if any(a in sw for a,_ in l):c[k]=[(sw.get(a,a),w) for a,w in l]
    pickle.dump(c,open(B+'out12/pt13.pkl','wb'));print('swapped',f())
else:print('already',f())

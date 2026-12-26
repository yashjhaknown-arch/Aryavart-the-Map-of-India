# links of the new pass where they are better, else the older ones -> out12/link13.pkl
import pickle
B='./'
a=pickle.load(open(B+'out12/link12_old.pkl','rb'));b=pickle.load(open(B+'out12/link12.pkl','rb'));T=set(pickle.load(open(B+'out12/fix.pkl','rb')));s=lambda k:(k[1][2] if k[0]==1 else k[1][1]) if k[0] else None;kept=[]
for st in b:
    old={x[0]:x for x in a[st]}
    for j,x in enumerate(b[st]):
        o=old[x[0]]
        if f'{st}-{x[0]}' not in T and s(o[2]) is not None and s(o[2])!=s(x[2]):b[st][j]=o;kept.append((st,x[0]))
pickle.dump(b,open(B+'out12/link13.pkl','wb'));print('kept the older link',kept)

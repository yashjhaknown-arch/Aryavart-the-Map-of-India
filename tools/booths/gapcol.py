# a sheet on which one candidate's column was not printed although the printed total counts it: the missing votes are the total less the others.
# gapcol.py KEY seat columns-printed position-of-the-gap  (accepted only when the filled column adds up to an official candidate not matched otherwise)
import sys,pickle;S='work/b14/';K,a,W,g=sys.argv[1],*map(int,sys.argv[2:5]);L=int(sys.argv[5]) if len(sys.argv)>5 else 2# L: columns in front
P=pickle.load(open(S+f'par_{K}.pkl','rb'));d=P[a];B=[];bad=[]
for b in d['B']:
    h=list(b['h']);v=list(b['v']);t=b['t'];B.append({**b,'v':v[:g]+[t-sum(v)]+v[g:]})
for b in d['bad']:
    v=b['v'] if isinstance(b,dict) else b[2];w=b['w'] if isinstance(b,dict) else b[3]
    if len(w)<L+W+1 or None in w[:L+1+W]:bad.append(b);continue
    c,t=w[L:L+W],w[L+W];z=t-sum(c)
    if 0<=z<=60:B.append({'p':b['p'] if isinstance(b,dict) else b[0],'y':b['y'] if isinstance(b,dict) else b[1],'h':w[:L],'v':c[:g]+[z]+c[g:],'t':t,'e':w[L+1+W:],'fix':0,'lab':'','ps':w[0]})
    else:bad.append(b)
B.sort(key=lambda b:(b['p'],b['y']));print(a,'before',len(d['B']),'now',len(B),'left',len(bad),'filled column',sum(b['v'][g] for b in B),[ (b['v'] if isinstance(b,dict) else b[2])[:6] for b in bad[:4]])
d['B'],d['bad'],d['k']=B,bad,W+1;pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4)

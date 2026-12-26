# all newer council results in one list (Punjab, Goa, Tripura) -> out/new.pkl
import pickle,unicodedata as U
N=pickle.load(open('out/n_pb.pkl','rb'))
for f in('n_ga','n_tr'):
  for c,z in pickle.load(open('out/'+f+'.pkl','rb')).items():
    if z['h']:
      n=z['h'][1].replace('Smt-alo','Alo')
      if n.endswith(' Ro'): n+='y'
      z['h'][1]=n
      if n in('Velha','Majumder A'): z['h']=0      # a broken line of the source, not a name
    z['w']=[w for w in z['w'] if len(w[1])>4]
    if z['h'] or z['w']: N[c]=z
for c,z in N.items():
  for w in z['w']: w[0]=''.join(str(U.digit(ch)) if ch.isdigit() else ch for ch in w[0])
# only councils that lie on the map, in their own state
K=pickle.load(open('out/key.pkl','rb'));w={}
for s,(v,g) in K.items():
  for c in g: w.setdefault(c,set()).add(s[:2])
P={k:st for f,st in(('n_pb','pb'),('n_ga','ga'),('n_tr','tr')) for k in pickle.load(open(f'out/{f}.pkl','rb'))}
bad=[k for k in N if k=='0' or not str(k).isdigit() or w.get(k,{P[k]})!={P[k]}]
for k in bad: N.pop(k)
pickle.dump(N,open('out/new.pkl','wb'));print(len(N),'councils, left out',bad)

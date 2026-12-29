# seats read as pictures go into the set they belong to: merge.py KEY [XKEY]
import pickle,sys,shutil,os
B='work/b14/par_';K=sys.argv[1];X=sys.argv[2] if len(sys.argv)>2 else K+'x';P=pickle.load(open(B+K+'.pkl','rb'));Q=pickle.load(open(B+X+'.pkl','rb'))
if not os.path.exists(B+K+'_0.pkl'):shutil.copy(B+K+'.pkl',B+K+'_0.pkl')
n=[]
for k,d in Q.items():
    if len(d['B'])>.6*len((P.get(k) or {}).get('B',[])):P[k]=d;n.append(k)
P={k:v for k,v in P.items() if v};pickle.dump(P,open(B+K+'.pkl','wb'),4);print(K,'from pictures',n,'in all',len(P))

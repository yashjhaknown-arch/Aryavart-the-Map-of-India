# villages with their people, seat and middle, for the checks of the outlines -> out12/w1s.pkl
import pickle,pandas as pd,json,collections,sys
B='./'
D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv')
print([c for c in D.columns if c[0]!='_'][:60])
S=pickle.load(open(B+'out12/pt_m.pkl','rb'));W=pd.read_pickle(B+'out/w1.pkl');print(list(W.columns));W=W.drop_duplicates('tv').set_index('tv')
pickle.dump(W[[c for c in W.columns if c!='g']],open(B+'out12/w1s.pkl','wb'))

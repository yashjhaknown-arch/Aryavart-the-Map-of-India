# over.py KEY…: named candidates with more booth votes than the final result has (recent years: "Other candidates" are only placeholders)
import pickle,sys
D='work/b14/'
for k in sys.argv[1:]:
    M=pickle.load(open(D+f'mt_{k}.pkl','rb'));n=0;o=[]
    for a,m in sorted(M.items(),key=lambda t:str(t[0])):
        L=[(m['of'][q][0],m['of'][q][1],m['of'][q][2],int(m['T'][c]),c) for c,q in sorted(m['map'].items()) if q<len(m['of'])]
        x=[z for z in L if not z[0].startswith('Other cand') and z[3]>1.004*z[2]+6]
        if x:o.append((a,[(z[0][:16],z[1],z[2],z[3],z[4]) for z in x],'others',sorted([z[3] for z in L if z[0].startswith('Other cand')],reverse=True)[:5]))
    print(k,len(o),*o,sep='\n   ')

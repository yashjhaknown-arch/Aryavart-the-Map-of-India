# postal.py KEY…: a last row without a number that makes the seat equal to the official result, or whose label speaks of the postal ballot, is the postal line and goes out;
# a row without a number between booth 36 and booth 37 can only be 36A (between 36A and 37: 36B)
import sys,pickle,re
sys.path.insert(0,'work/b14');import off
S='work/b14/'
ST=dict(hr='Haryana',py='Puducherry',ap='Andhra_Pradesh',mh='Maharashtra')
for k in sys.argv[1:]:
    m=re.match(r'([a-z]{2})(\d\d)(v?)$',k);st,y=ST[m[1]],2000+int(m[2]);P=pickle.load(open(S+f'par_{k}.pkl','rb'));o=n=0
    for a,d in P.items():
        while d['B'] and d['B'][-1].get('ps') is None:
            b=d['B'][-1];O=off.AE.get((st,y,a,'0')) if m[3] else None;s=sum(x['t'] or sum(x['v']) for x in d['B']);t=sum(c[2] for c in O if c[1]!='NOTA') if O else 0
            if not(t and s==t or re.search(r'post|R-0|filled|ballot|to be|from an|PBP|^ded$|^ed on$|No\. of',b['lab'],re.I) or (b['t'] or 0)<60):break
            d['T'].append(d['B'].pop()['v']);o+=1
        L=d['B']
        for j in range(1,len(L)-1):
            if L[j].get('ps') is None:
                p,q=str(L[j-1].get('ps')),str(L[j+1].get('ps'));u=re.match(r'(\d+)([A-C]?)$',p);w=re.match(r'(\d+)$',q)
                if u and w and int(w[1])==int(u[1])+1:L[j]['ps']=u[1]+chr(ord(u[2] or '@')+1);n+=1
    pickle.dump(P,open(S+f'par_{k}.pkl','wb'),4);print(k,'postal lines out',o,'numbered',n,'still without',sum(b.get('ps') is None for d in P.values() for b in d['B']))

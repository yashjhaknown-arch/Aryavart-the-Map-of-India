# all sheets of a set through skew.py, compared with what is in use: skall.py KEY FOLDER STATE YEAR PART/PARTS [first seat number offset]
import sys,os,io,json,pickle,re,collections
sys.path.insert(0,'work/b14')
import skew,off
B=skew.B;K,D,ST,Y,PT=sys.argv[1:6];a,b=map(int,PT.split('/'));LS={i:c for i,n,c,*_ in json.load(open(B+'../booth/acpoly.json'))}
def seat(n):return ('ap',n-119) if n>119 else ('ts',n)
def rows(n,W):
    O,st=skew.read(B+f'f/{D}/{n}.pdf',W)
    if len(O)<150 and len(st)>1:
        q=skew.joined(B+f'f/{D}/{n}.pdf',W);have={tuple(r['v']) for r in O};O+=[r for r in q[1] if tuple(r['v']) not in have];O.sort(key=lambda r:(r['p'],r['y']));st.append(f'joined {q[0]} side {q[2]}')
    O=[r for r in O if r['t']<=2600];m=max((len(r['h']) for r in O),default=0);C=[]
    for c in range(m):
        z=[r['h'][c] if c<len(r['h']) else None for r in O];C.append((sum(1 for x,y in zip(z,z[1:]) if x and y and y-x in(1,2)),c))
    return O,st,sorted(C,reverse=True)
if __name__=='__main__':
    F=(list(map(int,sys.argv[6].split(','))) if len(sys.argv)>6 else sorted(int(f[:-4]) for f in os.listdir(B+f'f/{D}') if f.endswith('.pdf')))[a::b];R={}
    for n in F:
        s,k=seat(n);ls=LS.get(f'{s}-{k}')
        if not ls:continue
        o=off.GE.get(('Andhra_Pradesh',int(Y),ls+(17 if n>119 else 0),'0'))
        if not o:continue
        W=sum(1 for c in o if c[1]!='NOTA')
        try:R[n]=(W,)+rows(n,W)
        except Exception as e:R[n]=(W,[],[str(e)[:60]],[])
    pickle.dump(R,open(B+f'sk_{K}{sys.argv[7] if len(sys.argv)>7 else ''}_{a}.pkl','wb'),4)

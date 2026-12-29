# Puducherry: "1/12A" is booth 12A of seat 1 (the stroke is read as nothing or as a 1); a row without number between 2 and 3 is 2A, between 12 and 14 is 13. fixpy.py KEY…
import pickle,re,sys;S='work/b14/'
def sp(x):
    m=re.match(r'(\d+)([A-Z]?)$',str(x));return (int(m[1]),m[2]) if m else None
for k in sys.argv[1:]:
    P=pickle.load(open(S+f'par_{k}.pkl','rb'));o=[]
    for a in sorted(P):
        B=P[a]['B']
        if not B:continue
        for b in B:# "21/01" in one word
            m=re.match(r'\d{1,2}\s*/\s*0*(\d{1,3})\s*([A-Z]?)',str(b.get('lab') or ''))
            if b.get('ps') is None and m:b['ps']=int(m[1]) if not m[2] else m[1]+m[2]
        best=None
        for pre in('',str(a),str(a)+'1','0'+str(a)):
            q=[]
            for b in B:
                x=str(b.get('ps') or '');q.append(sp(x[len(pre):]) if x.startswith(pre) and x[len(pre):] else None)
            s=sum(1 for u,v in zip([(0,'')]+q,q) if u and v and (v==(u[0]+1,'') or v==(u[0],'A') and u[1]=='' or v==(u[0]+1,'')));
            s+=4*bool(q[0] and q[0]==(1,''))
            if best is None or s>best[0]:best=(s,pre,q)
        s,pre,q=best
        for i in range(len(q)):
            if q[i] is None:
                u=q[i-1] if i else (0,'');v=q[i+1] if i+1<len(q) else None
                if u and v and v==(u[0]+2,''):q[i]=(u[0]+1,'')
                elif u and v and u[1]=='' and v==(u[0]+1,''):q[i]=(u[0],'A')
        seen=set()
        for b,x in zip(B,q):
            n=None if x is None or x in seen or not x[0] else (x[0] if not x[1] else f'{x[0]}{x[1]}');seen.add(x);b['ps']=n;b['h']=[n] if n else []
        no=sum(b['ps'] is None for b in B);o.append((a,len(B),pre,s,no)) if pre or no else None
    pickle.dump(P,open(S+f'par_{k}.pkl','wb'),4);print(k,'seat, booths, prefix, steps of one, without number',o)

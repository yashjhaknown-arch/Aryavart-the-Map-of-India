# allow.py : the 2011 districts each seat may reach into (seats of the 2008 order keep to the districts of February 2004) -> out12/allow.pkl {st:(codes per row of U, {seat:set})}
import pickle,numpy as np,pandas as pd,shapely,collections,sys
B='./'
LINK=dict(pb='049-050 053-054 051-052 048-052',hr='086-087 088-089 087-089 087-088',rj='126-131 130-131 125-131',cg='414-415 416-417',mp='466-467 460-461 464-465 462-463 458-459',gj='492-493',ka='581-582 583-584 579-580',tn='630-631 615-616 632-633 610-633',wb='342-343',up='201-202')
EXTRA={'br-30':{'205','206'},'gj-35':{'473','474'},'mh-180':{'519'},'ap-53':{'541','545'},'ap-67':{'541','546'}}
STS='up mp rj mh od br wb ka gj cg ap tn ts pb hr kl uk hp ga'.split()
def rows(st):
    D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));return D
if __name__=='__main__':
    W=pd.read_pickle(B+'out/w1.pkl');key={(a,round(x,6),round(y,6)):c for a,x,y,c in zip(W.tv,W.x,W.y,W.pc11_d_id.astype(str).str.zfill(3))};pt=pickle.load(open(B+'out12/pt13.pkl','rb'));C=pd.read_pickle(B+'out/cen.pkl');K=C.kp.fillna(0).to_dict();out={}
    for st in STS:
        D=rows(st);U=D['u'];S=D['s'];S=S[S.w>0];code=np.array([key[a,round(x,6),round(y,6)] for a,x,y in zip(U.tv,U.x,U.y)]);n=collections.defaultdict(collections.Counter);cnt=collections.Counter(U.tv.values);J={j:i for j,i,_ in D['seats']};N={i:a for _,i,a in D['seats']}
        for tv,c in zip(U.tv.values,code):
            l=pt.get(tv) or [];z=sum(w for _,w in l) or 1
            for i,w in l:n[i][c]+=K.get(tv,0)*w/z/cnt[tv]
        g=shapely.make_valid(np.array(U.g.values,dtype=object));a,b=shapely.STRtree(shapely.points(S.x.values,S.y.values)).query(g,predicate='intersects') if False else (None,None);T=shapely.STRtree(g);q,u=T.query(shapely.points(S.x.values,S.y.values),predicate='intersects');m=collections.defaultdict(collections.Counter)
        for i,k in zip(q,u):m[J[S.j.values[i]]][code[k]]+=1
        L=collections.defaultdict(set)
        for p in LINK.get(st,'').split():x,y=p.split('-');L[x].add(y);L[y].add(x)
        al={};bad=[];lk=[]
        for i in N:
            if not n[i]:print('no people',i);continue
            d=n[i].most_common(1)[0][0];ds=m[i].most_common(1)[0][0] if sum(m[i].values())>=25 else d
            if d!=ds:bad.append((i,N[i],d,round(n[i][d]/sum(n[i].values()),2),ds,round(m[i][ds]/sum(m[i].values()),2)))
            if i not in EXTRA and m[i][ds]>.5*sum(m[i].values()) and i!='wb-157':d=ds
            al[i]=({d}|L.get(d,set())|EXTRA.get(i,set())) if i!='mh-180' else {'519'};t=sum(m[i].values()) or 1;tp=sum(n[i].values())
            for y in L.get(d,()):
                if m[i][y]/t>.03 or n[i][y]/tp>.03:lk.append((i,N[i],d,y,'stations',round(m[i][y]/t,2),'people',round(n[i][y]/tp,2)))
        out[st]=(code,al);wrong=sum(n[i][c] for i in n for c in n[i] if i in al and c not in al[i]);print(st,'places',len(U),'districts',len(set(code)),'people outside',round(wrong),'stations outside',sum(m[i][c] for i in m for c in m[i] if i in al and c not in al[i]),'of',len(S),'main differs',bad);[print('   link',*x) for x in lk]
    pickle.dump(out,open(B+'out12/allow.pkl','wb'))

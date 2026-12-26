# join the mapped tunnels with the 68 known ones
import pickle,json,numpy as np,re,collections
U=pickle.load(open('rv/tu.pkl','rb'));R=json.load(open('./site/data/rivers.json'));K=R['t']
def dist(x,lo,la):
    f=np.cos(np.radians(la));return float((np.hypot((x['p'][:,0]-lo)*f,x['p'][:,1]-la)*111.32).min())
used={};free=[]
for i,t in enumerate(K):
    if t[1]>1:continue
    s='road' if t[1]==0 else 'rail';C=[]
    for j,x in enumerate(U):
        if x['s']!=s:continue
        d=dist(x,t[2],t[3])
        if d<12:
            r=x['km']/t[5];nm=any(len(w)>4 and w.lower() in ' '.join(x['n']).lower() for w in re.findall(r'[A-Za-z]+',t[0]) if w.lower() not in('tunnel','mumbai','expressway','railway','road'))
            C.append((abs(np.log(r))*3+d*.25-(1.5 if nm else 0),d,r,nm,j))
    C.sort();b=C[0] if C else None
    ok=b and (b[3] and .5<b[2]<1.6 and b[1]<12 or .85<b[2]<1.15 and b[1]<6 or .9<b[2]<1.1 and b[1]<10)
    if ok and b[4] not in used:used[b[4]]=i
    else:free.append((i,b))
print('joined',len(used),'free',len(free))
for i,b in free:
    x=U[b[4]] if b else None;print('FREE',K[i][0],K[i][5],K[i][2:4],'| best:',b and (round(b[1],1),round(b[2],2),b[3],x['n'][:1],round(x['km'],2),b[4] in used))
for j,i in used.items():
    x=U[j];d=dist(x,K[i][2],K[i][3])
    if d>3 or abs(x['km']/K[i][5]-1)>.12:print('CHECK',K[i][0],K[i][5],'<->',x['n'][:2],round(x['km'],2),round(d,1),'km away')
pickle.dump((used,free),open('rv/tm.pkl','wb'))

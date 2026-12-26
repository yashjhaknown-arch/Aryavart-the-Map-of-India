import json,pickle,re,subprocess,time,urllib.parse,sys      # the growth 2001-2011 that the encyclopedia states for every district, with its wording -> au/wg.pkl
B='./'
one,m=pickle.load(open(B+'au/one.pkl','rb'))
F=[(g['properties']['i'],g['properties']['n']) for g in json.load(open('./site/data/local.json'))['objects']['d']['geometries']]
N={i[2:]:n for i,n in F};D=[d for d in m];T={d:N[d]+' district' for d in D};R={}
def ask(titles):
    q=urllib.parse.urlencode(dict(action='query',prop='revisions',rvprop='content',rvslots='main',redirects=1,format='json',formatversion=2,titles='|'.join(titles)))
    r=subprocess.run(['curl','-s','-m','40','-A','census-check/1.0','https://en.wikipedia.org/w/api.php','--data',q],capture_output=True,text=True).stdout
    return json.loads(r)
import os
L=sorted(set(T.values()));C=pickle.load(open(B+'au/wg.pkl','rb'))[1] if os.path.exists(B+'au/wg.pkl') else {};L=[t for t in L if t not in C]
for k in range(0,len(L),50):
    try:j=ask(L[k:k+50])
    except Exception:print('told to wait');break
    q=j['query'];mv={x['from']:x['to'] for x in q.get('normalized',[])+q.get('redirects',[])}
    pg={p['title']:(p['revisions'][0]['slots']['main']['content'] if 'revisions' in p else None) for p in q['pages']}
    for t in L[k:k+50]:
        u=t
        for _ in range(3):u=mv.get(u,u)
        C[t]=(u,pg.get(u))
    print(k,len(pg),flush=True);pickle.dump((T,C),open(B+'au/wg.pkl','wb'));time.sleep(25)
pickle.dump((T,C),open(B+'au/wg.pkl','wb'))

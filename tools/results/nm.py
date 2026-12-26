import json,glob,difflib,re,collections      # one way of writing a seat's name, and how far two names are apart
S='./out12/';cur=json.load(open(S+'held.json'))['cur']
n=lambda s:re.sub(r'[^a-z]','',re.sub(r'\(.*?\)','',str(s).lower()))
def norm(s):
    s=n(s)
    for a,b in(('ph','f'),('kh','k'),('th','t'),('dh','d'),('bh','b'),('gh','g'),('chh','c'),('ch','c'),('sh','s'),('jh','j'),('ck','k'),('w','v'),('z','j'),('q','k'),('x','ks'),('ee','i'),('oo','u'),('ou','u'),('au','o'),('ai','e'),('ei','e'),('y','i'),('nagara','nagar'),('puram','pur'),('pura','pur'),('pore','pur'),('garha','gar')):s=s.replace(a,b)
    s=re.sub(r'(.)\1+',r'\1',s);s=re.sub(r'[aeiouh]','',s[1:]) and s[0]+re.sub(r'[aeiouhm]','',s[1:]) or s
    return s
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1):q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]

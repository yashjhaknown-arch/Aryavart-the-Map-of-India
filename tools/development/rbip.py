# reads tables of the Reserve Bank's handbook
import re,html,json,sys
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s):super().__init__();s.T=[];s.st=[];s.c=None
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='table':s.st.append([])
        elif t=='tr' and s.st:s.st[-1].append([])
        elif t in('td','th') and s.st and s.st[-1]:s.c=['',int(a.get('colspan') or 1)]
        elif t=='br' and s.c:s.c[0]+=' '
    def handle_endtag(s,t):
        if t in('td','th') and s.c is not None and s.st and s.st[-1]:s.st[-1][-1].append((re.sub(r'\s+',' ',s.c[0]).strip(),s.c[1]));s.c=None
        elif t=='table' and s.st:s.T.append(s.st.pop())
    def handle_data(s,d):
        if s.c is not None:s.c[0]+=d
def table(i):
    p=P();p.feed(open(f'dl9/rv/{i}.html',errors='ignore').read());R={};t=max(p.T,key=lambda t:sum(len(r) for r in t));
    yrs=None;note=''
    for r in t:
        c=[x[0] for x in r]
        if len(c)<2:note+=(' | '+c[0]) if c and len(c[0])>30 else '';continue
        if re.match(r'State|Region',c[0]) or (not c[0] and re.match(r'(19|20)\d\d',c[1])):yrs=c[1:];continue
        if yrs and re.match(r'^(19|20)\d\d',c[0]) and all(re.match(r'^(19|20)\d\d',x) for x in c if x):yrs=c;continue
        if yrs and len(c)-1==len(yrs):
            for y,v in zip(yrs,c[1:]):
                v=re.sub(r'[^\d.\-]','',v)
                try:R.setdefault(c[0],{})[y]=float(v)
                except:pass
    return R,note
if __name__=='__main__':
    for i in map(int,sys.argv[1:]):
        R,n=table(i);k=[x for x in R if 'UTTAR PRADESH' in x.upper()];a=[x for x in R if re.search('INDIA|TOTAL',x.upper())];Y=list(R[k[0]]) if k else [];print(i,len(R),Y[:1],Y[-3:],[R[k[0]][y] for y in Y[-3:]] if k else '',a[:2],[R[a[0]].get(y) for y in Y[-3:]] if a else '',n[:300])

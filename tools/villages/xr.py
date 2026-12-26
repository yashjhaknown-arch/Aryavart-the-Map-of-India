# words and their places on a page, from the text layer of a scanned gazette
import re,html
def pages(f):
  t=open(f,encoding='utf8',errors='replace').read()
  for o in re.findall(r'<OBJECT.*?</OBJECT>',t,re.S):
    m=re.search(r'height="(\d+)"[^>]*width="(\d+)"|width="(\d+)"[^>]*height="(\d+)"',o);W=[]
    for a,x in re.findall(r'<WORD[^>]*coords="([^"]+)"[^>]*>(.*?)</WORD>',o,re.S):
      c=[float(v) for v in a.split(',')[:4]];x=html.unescape(re.sub('<[^>]+>','',x)).strip()
      if x: W.append((min(c[0],c[2]),min(c[1],c[3]),max(c[0],c[2]),max(c[1],c[3]),x))
    yield W
def rows(W):  # words grouped into text rows
  W=sorted(W,key=lambda w:(w[1]+w[3])/2);R=[]
  for w in W:
    y=(w[1]+w[3])/2;h=w[3]-w[1]
    if R and abs(R[-1][0]-y)<.55*max(18,min(h,45)): R[-1][1].append(w);n=len(R[-1][1]);R[-1][0]+=(y-R[-1][0])/n
    else: R.append([y,[w]])
  return [(y,sorted(q)) for y,q in R]
def cells(q,gap=1.0):  # words of a row joined into cells by gaps
  o=[]
  for w in q:
    h=w[3]-w[1]
    if o and w[0]-o[-1][2]<gap*max(h,22): o[-1][2]=w[2];o[-1][3]+=' '+w[4]
    else: o.append([w[0],w[1],w[2],w[4]])
  return [(round(a),round(c),s) for a,_,c,s in o]

# which seat a sheet belongs to: size of the booths in the order of their numbers, against another election of both seats
import pickle,sys,re,numpy as np;sys.path.insert(0,'work/booth')
from rapidfuzz import fuzz
B='work/booth/raw/'
def seat(k,name):
    R=pickle.load(open(B+k+'.pkl','rb'));n=lambda s:re.sub('[^a-z]','',s.split('|')[0].lower());x=max(R,key=lambda x:fuzz.ratio(n(x['n']),n(name)));return x if fuzz.ratio(n(x['n']),n(name))>84 else None
def size(x):return np.array([sum(map(int,v)) for v in x['v']],float)
def sim(a,b,w=40,m=14):
    q=[]
    for i in range(0,len(a)-w+1,w//2):
        u=a[i:i+w];best=-1
        for o in range(-m,m+1):
            j=i+o
            if j<0 or j+w>len(b):continue
            v=b[j:j+w];c=np.corrcoef(u,v)[0,1]
            if c==c:best=max(best,c)
        if best>-1:q.append(best)
    return round(float(np.mean(q)),2) if q else None
if __name__=="__main__":
  for k,A,b,Y in(('cg2019','Bemetara','Navagarh',('cg2024',)),('cg2019','Beltara','Takhatpur',('cg2024',)),('ts2019','Mahbubnagar','Narayanpet',('ts2024','ts2009')),('gj2019','Mahudha','Nadiad',('gj2024','gj2022v','gj2014')),('dl2019','Ambedkar Nagar','Kalkaji',('dl2024','dl2015v')),('pb2019','Bholath','Phagwara',('pb2024','pb2017v')),('uk2019','Mussoorie','Rajpur Road',('uk2024','uk2017v','uk2014')),('ap2019','Polavaram','Ungutur',('ap2024','ap2014')),('uk2009','Pauri','Srinagar',('uk2014','uk2017v'))):
      o=[]
      for n in(A,b):
          x=seat(k,n)
          if x is None:o.append((n,'none'));continue
          for y in Y:
              for m in(A,b):
                  z=seat(y,m)
                  if z is not None:o.append((n+' sheet~'+m+' '+y,sim(size(x),size(z)),len(z['b'])))
      print(k,len(seat(k,A)['b']),*o,sep='\n    ')

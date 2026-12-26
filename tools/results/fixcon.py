# corrections to the source: Tripura's old seats carry today's names; Andhra Pradesh 2004 lost first letters
import pickle,re,sys,collections
B='.';sys.path.insert(0,B);sys.argv=['x',B]
import importlib.util
sp=importlib.util.spec_from_file_location('b4','../tools/seats/b4.py');b4=importlib.util.module_from_spec(sp);sp.loader.exec_module(b4)
CON=pickle.load(open(B+'/out/con.pkl','rb'));AE=pickle.load(open(B+'/out12/ae.pkl','rb'));fx=collections.Counter();ex=[]
TR={}
for (s,y,no),r in AE.items():
    if s=='Tripura' and y==2003:TR[no]=b4.cn(re.sub(r'\s*%.*','',str(r[0][5])))
let=lambda s:re.sub('[^a-z]','',s.lower())
for c in CON:
    if c['st']=='Tripura' and 1977<=c['y']<=2012 and c['dl']==3 and c['no'] in TR:
        if c['name']!=TR[c['no']]:fx['tripura names']+=1
        c['name']=TR[c['no']];continue
    g=AE.get((c['st'],c['y'],c['no']))
    if not g or c['by']:continue
    m=str(g[0][5]);a,b=let(re.sub(r'\((sc|st)\)','',m.lower())),let(c['name'])
    if a!=b and a[1:]==b and len(b)>3:ex.append((c['st'],c['y'],c['name'],m));c['name']=b4.cn(m);fx['seat names']+=1
    if c['y']==2004:
        for q in c['c']:
            w=[r for r in g if abs(r[2]-q[2])<=max(400,.02*q[2])];x=let(q[0])
            for r in w:
                f=let(r[0])
                if f!=x and len(x)>3 and len(f)>len(x) and f.endswith(x) and len(f)-len(x)<=3:ex.append((c['st'],q[0],r[0]));q[0]=b4.tc(r[0]);fx['people '+c['st']]+=1;break
print(fx,len(ex),ex[:6],ex[-6:]);pickle.dump(CON,open(B+'/out12/con12.pkl','wb'))

# a small reader for numbers in table cells: train.py out.onnx epochs data.pkl …
import sys;sys.path.insert(0,'work/ocr/lib')
import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,pickle,random,time,collections,os
torch.set_num_threads(4);torch.manual_seed(1);random.seed(1);np.random.seed(1)
AB='0123456789()ABCD'
class Net(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b,k=3,p=1:nn.Sequential(nn.Conv2d(a,b,k,padding=p,bias=False),nn.BatchNorm2d(b),nn.ReLU())
        s.f=nn.Sequential(c(1,24),nn.MaxPool2d(2),c(24,48),nn.MaxPool2d((2,1)),c(48,72),nn.MaxPool2d((2,1)),c(72,96,(4,3),(0,1)));s.t=nn.Sequential(nn.Conv1d(96,96,5,padding=2),nn.ReLU(),nn.Dropout(.1),nn.Conv1d(96,len(AB)+1,1))
    def forward(s,x):return s.t(s.f(x).squeeze(2))
def spoil(g):# the same cell from a worse scanner
    g=g.astype(np.float32)/255;h,w=g.shape;r=random.random
    if r()<.5:
        k=random.uniform(.32,.9);t=F.interpolate(torch.from_numpy(g)[None,None],size=(max(8,int(h*k)),max(6,int(w*k))),mode='area');g=F.interpolate(t,size=(h,w),mode='bilinear',align_corners=False)[0,0].numpy()
    if r()<.3:
        k=random.uniform(-.18,.18);sh=(np.arange(h)-h/2)*k;ix=np.clip(np.arange(w)[None,:]+np.round(sh)[:,None].astype(int),0,w-1);g=np.take_along_axis(g,ix,1)
    if r()<.35:# rests of a printed line, or a pen stroke
        y=random.randrange(h);v=random.uniform(0,.6)
        if r()<.5:
            y=random.choice([random.randrange(0,4),random.randrange(h-4,h)]);g=g.copy();g[y:y+random.randint(1,2),random.randrange(0,max(1,w//2)):]=v
        else:
            x=random.choice([random.randrange(0,4),random.randrange(w-4,w)]);g=g.copy();g[:,x:x+random.randint(1,2)]=v
    if r()<.6:g=g+np.random.normal(0,random.uniform(.02,.14),g.shape).astype(np.float32)
    if r()<.5:g=np.clip(g,0,1)**random.uniform(.55,1.8)
    if r()<.3:g=np.roll(g,random.randint(-2,2),0)
    return np.clip(g,0,1)
def batch(D,I,aug):
    L=[spoil(D[i][0]) if aug else D[i][0].astype(np.float32)/255 for i in I];w=max(l.shape[1] for l in L);w+=w%2;X=np.ones((len(L),1,32,w),np.float32)
    for n,l in enumerate(L):
        o=0;X[n,0,:,o:o+l.shape[1]]=l
    T=[[AB.index(c)+1 for c in D[i][1]] for i in I];return torch.from_numpy(X),torch.tensor([t for q in T for t in q]),torch.tensor([len(q) for q in T]),torch.tensor([(l.shape[1]+1)//2 for l in L])
if __name__=='__main__':
    D=[]
    for f in sys.argv[3:]:D+=[d for d in pickle.load(open(f,'rb')) if all(c in AB for c in d[1]) and 0<len(d[1])<=8 and d[0].shape[1]//2>=2*len(d[1]) and d[0].shape[1]<240]
    c=collections.Counter(len(t) for _,t in D);one=[i for i,d in enumerate(D) if len(d[1])==1];random.shuffle(D);nv=min(4000,len(D)//12);V,D=D[:nv],D[nv:];print(len(D),'cells to learn',len(V),'to test',dict(c),flush=True)
    N=Net();print(sum(p.numel() for p in N.parameters()),'numbers');E=int(sys.argv[2]);B=128;st=len(D)//B*E
    op=torch.optim.AdamW(N.parameters(),2e-3,weight_decay=1e-3);sc=torch.optim.lr_scheduler.OneCycleLR(op,4e-3,total_steps=st+1,pct_start=.15);t=time.time()
    for e in range(E):
        N.train();I=list(range(len(D)));random.shuffle(I);C=[sorted(I[a:a+B*20],key=lambda i:D[i][0].shape[1]) for a in range(0,len(I),B*20)];Q=[c[a:a+B] for c in C for a in range(0,len(c),B)];random.shuffle(Q);tot=0
        for b in Q[:len(D)//B]:
            if len(b)<8:continue
            X,T,tl,il=batch(D,b,True);y=N(X).permute(2,0,1).log_softmax(2);l=F.ctc_loss(y,T,il.clamp(max=y.shape[0]),tl,zero_infinity=True);op.zero_grad();l.backward();nn.utils.clip_grad_norm_(N.parameters(),3);op.step();sc.step();tot+=l.item()
        N.eval();ok=0;bad=[]
        with torch.no_grad():
            J=sorted(range(len(V)),key=lambda i:V[i][0].shape[1])
            for a in range(0,len(J),256):
                b=J[a:a+256];X,T,tl,il=batch(V,b,False);K=N(X).argmax(1).numpy()
                for q,i in zip(K,b):
                    s=''.join(AB[c-1] for t,c in enumerate(q) if c and (t==0 or c!=q[t-1]))
                    if s==V[i][1]:ok+=1
                    else:bad.append((V[i][1],s))
        print(e+1,'loss',round(tot/max(1,len(Q)),4),'right',round(ok/len(V)*100,2),'%',round(time.time()-t),'s',bad[:8],flush=True)
    N.eval();torch.save(N.state_dict(),sys.argv[1][:-5]+'.pt')
    torch.onnx.export(N,torch.ones(2,1,32,64),sys.argv[1],input_names=['x'],output_names=['y'],dynamic_axes={'x':{0:'b',3:'w'},'y':{0:'b',2:'t'}},opset_version=17,dynamo=False)

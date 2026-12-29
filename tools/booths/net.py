# the own reader: pictures of cells → numbers, with how sure it is
import numpy as np,onnxruntime as ort,os
AB='0123456789()ABCD';S=None;M=os.environ.get('NET','work/ocr/net.onnx')
def sess():
    global S
    if S is None:o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1;S=ort.InferenceSession(M,o,providers=['CPUExecutionProvider'])
    return S
def read2(L,alt=False):
    s=sess();R=[None]*len(L);I=sorted(range(len(L)),key=lambda i:L[i].shape[1])
    for a in range(0,len(I),128):
        b=I[a:a+128];w=max(L[i].shape[1] for i in b);w+=w%2;X=np.ones((len(b),1,32,w),np.float32)
        for n,i in enumerate(b):X[n,0,:,:L[i].shape[1]]=L[i]
        Y=s.run(None,{'x':X})[0];Y=Y-Y.max(1,keepdims=True);P=np.exp(Y);P/=P.sum(1,keepdims=True);K=P.argmax(1)
        for n,i in enumerate(b):
            T=(L[i].shape[1]+1)//2;q=K[n][:T];o='';co=1.;al=[]
            t=0
            while t<T:
                c=q[t];u=t
                while u+1<T and q[u+1]==c:u+=1
                p=P[n][:,t:u+1]
                if c:
                    m=int(p[c].argmax());co=min(co,float(p[c].max()));z=p[:,m].copy();z[c]=0;z[0]=0;d=int(z.argmax());al.append((AB[d-1],float(z[d])));o+=AB[c-1]
                t=u+1
            R[i]=(o,co,al) if alt else (o,co)
    return R
def read(L):return [r[0] for r in read2(L)]

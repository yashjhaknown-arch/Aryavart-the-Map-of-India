import sys;sys.path.insert(0,'work/ocr')
import grid,cv2,numpy as np,onnxruntime as ort,time,collections,pymupdf
M='work/ocr/lib/rapidocr_onnxruntime/models/ch_PP-OCRv3_rec_infer.onnx'
o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1;S=None
def sess():
    global S,CH
    if S is None:
        S=ort.InferenceSession(M,o,providers=['CPUExecutionProvider']);CH=['']+S.get_modelmeta().custom_metadata_map['character'].splitlines()+[' ']
    return S
def read(L):# pictures of cells → words
    s=sess();R=['']*len(L);I=sorted(range(len(L)),key=lambda i:L[i].shape[1])
    for a in range(0,len(I),64):
        b=I[a:a+64];w=max(48,max(round(L[i].shape[1]*1.5) for i in b)+8);X=np.ones((len(b),3,48,w),np.float32)
        for n,i in enumerate(b):
            g=cv2.resize(L[i],(round(L[i].shape[1]*1.5),48),interpolation=cv2.INTER_CUBIC);X[n,:,:,:g.shape[1]]=(g-.5)/.5
        P=s.run(None,{s.get_inputs()[0].name:X})[0];K=P.argmax(2)
        for n,i in enumerate(b):
            q=K[n];R[i]=''.join(CH[c] for t,c in enumerate(q) if c and (t==0 or c!=q[t-1]))
    return R
def fix(s):
    s=s.strip().translate(str.maketrans({'O':'0','o':'0','Q':'0','D':'0','l':'1','I':'1','|':'1','i':'1','S':'5','s':'5','B':'8','Z':'2','z':'2','g':'9','q':'9','?':'7','b':'6','G':'6',' ':'','.':'',',':'','-':'','，':'','、':''}));return s
def layout(R):# numbers per row → where the sum of the candidates stands
    c=collections.Counter()
    for r in R:
        n=len(r)
        for a in(1,2,0,3):
            z=0
            for j in range(a,n):
                if r[j] is None:break
                if j-a>=2 and r[j]==z and z>0:c[(n,a,j)]+=1
                z+=r[j]
    return c
if __name__=='__main__':
    B='work/b14/f/'
    for a in sys.argv[1:]:
        f,n=a.split(':');x=pymupdf.open(B+f);im=grid.page(x[int(n)])
        if im.shape[0]>im.shape[1]*1.1:im=cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE)
        im=grid.straight(im);R,m=grid.table(im);k=collections.Counter(len(r) for r in R).most_common(1)[0][0];R=[r for r in R if len(r)==k]
        L=[grid.cut(im,c) for r in R for c in r];I=[i for i,q in enumerate(L) if q is not None];t=time.time();T=read([L[i] for i in I]);t=time.time()-t;X=['']*len(L)
        for i,s in zip(I,T):X[i]=fix(s)
        N=[[int(s) if s.isdigit() and len(s)<7 else None for s in X[i:i+k]] for i in range(0,len(X),k)];c=layout(N);print(a,k,'rows',len(N),'cells',len(I),'of',len(L),round(t,2),'s',c.most_common(2),'not a number',[s for s in X if not s.isdigit()][:12]);
        for i in range(0,min(len(X),3*k),k):print('  ',X[i:i+k])

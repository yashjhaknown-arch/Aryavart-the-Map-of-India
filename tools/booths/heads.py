# which seat does each page of a district's file belong to: heads.py KEY state
import sys;sys.path.insert(0,'work/ocr/lib');sys.path.insert(0,'work/ocr')
import grid,cv2,numpy as np,pymupdf,glob,re,json,pickle
from rapidocr_onnxruntime import RapidOCR
from rapidfuzz import fuzz
k,st=sys.argv[1:3];B='work/b14/f/';E=RapidOCR(intra_op_num_threads=1);AP=json.load(open(B+'../../booth/acpoly.json'));N={int(i.split('-')[1]):n for i,n,*_ in AP if i.split('-')[0]==st}
R={}
for f in sorted(glob.glob(B+k+'/*.pdf')):
    if re.match(r'\d+\.pdf',f.split('/')[-1]):continue
    d=pymupdf.open(f);last=None
    for n in range(len(d)):
        im=grid.page(d[n]);b=None
        for t in((0,180) if im.shape[1]>im.shape[0]*1.05 else (0,90,270)):
            x=im if not t else cv2.rotate(im,{90:cv2.ROTATE_90_CLOCKWISE,270:cv2.ROTATE_90_COUNTERCLOCKWISE,180:cv2.ROTATE_180}[t]);h=x[:int(x.shape[0]*(.42 if x.shape[0]>x.shape[1] else .4))];s=1500/h.shape[1];r,_=E(cv2.resize(h,None,fx=s,fy=s,interpolation=cv2.INTER_AREA));T=' '.join(q[1] for q in r or [] if float(q[2])>.5);g=len(re.findall('[A-Za-z]',T))
            c=[]
            for m in re.finditer(r'(?<!\d)(\d{1,2})\s*[-–.:_/]?\s*([A-Z][A-Za-z\' .-]{3,24})',T):
                a=int(m[1])
                if a in N:
                    q=fuzz.partial_ratio(N[a].lower().replace(' ',''),m[2].lower().replace(' ',''))
                    if q>=75:c.append((q,a))
            z=(max(c)[0] if c else 0,g,max(c)[1] if c else None,t)
            if b is None or z>b:b=z
            if z[0]>=88:break
        R[f.split('/')[-1],n]=b;print(f.split('/')[-1],n,im.shape,b,flush=True)
pickle.dump(R,open(B+k+'/heads.pkl','wb'))

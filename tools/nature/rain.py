# IMD 0.25 degree daily rain -> normals by month (1991-2020), each monsoon since 1991; npz for the page and the districts
import numpy as np,glob,datetime,sys
B='work/more/';Y={}
for f in sorted(glob.glob(B+'imd/r*.grd')):
    y=int(f[-8:-4]);n=366 if y%4==0 and(y%100 or y%400==0) else 365;a=np.fromfile(f,'<f4');assert a.size==n*129*135,(y,a.size)
    a=a.reshape(n,129,135);bad=a<0;a=np.where(bad,np.nan,a);m=np.array([(datetime.date(y,1,1)+datetime.timedelta(i)).month for i in range(n)])
    Y[y]=np.stack([np.where(np.isnan(a[m==k]).mean(0)>.3,np.nan,np.nanmean(a[m==k],0)*(m==k).sum()) for k in range(1,13)])
yy=sorted(Y);A=np.stack([Y[y] for y in yy]);np.savez_compressed(B+'rain.npz',A=A.astype('f4'),y=np.array(yy));print(yy[0],yy[-1],len(yy))
lat=6.5+.25*np.arange(129);w=np.cos(np.radians(lat))[:,None]*np.ones(135);ok=~np.isnan(A).any((0,1));print('cells',ok.sum())
N=np.nanmean(A[[y in range(1991,2021) for y in yy]],0);av=lambda g:(g*w)[ok].sum()/w[ok].sum();print('normal by month',[round(av(N[k])) for k in range(12)],'year',round(sum(av(N[k]) for k in range(12))),'Jun-Sep',round(sum(av(N[k]) for k in range(5,9))))
s=[(y,round(100*sum(av(Y[y][k]) for k in range(5,9))/sum(av(N[k]) for k in range(5,9)))) for y in yy];print(s)
t=N.sum(0);i=np.unravel_index(np.nanargmax(t),t.shape);print('wettest cell',lat[i[0]],66.5+.25*i[1],round(float(t[i])));i=np.unravel_index(np.nanargmin(np.where(ok,t,9e9)),t.shape);print('driest',lat[i[0]],66.5+.25*i[1],round(float(t[i])))

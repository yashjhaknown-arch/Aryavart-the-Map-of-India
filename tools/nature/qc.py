# compares every monsoon of the IMD grid with NASA POWER (MERRA-2 corrected) to find points of the grid that cannot be right
import numpy as np,glob,csv,warnings,sys;warnings.filterwarnings('ignore')
from scipy import ndimage as nd
B='work/more/'
z=np.load(B+'rain.npz');A=z['A'].astype(float);yy=list(z['y']);lat=6.5+.25*np.arange(129);lon=66.5+.25*np.arange(135)
la=np.arange(6.5,38.51,.5);lo=np.arange(68.125,97.51,.625);P=np.full((35,12,len(la),len(lo)),np.nan);D=[30,31,31,30];MD=[31,28.25,31,30,31,30,31,31,30,31,30,31]
for f in glob.glob(B+'pw/p_*.csv'):
    for r in csv.reader(open(f)):
        if len(r)==17 and r[0]=='PRECTOTCORR':
            i=round((float(r[2])-6.5)/.5);j=round((float(r[3])-68.125)/.625);P[int(r[1])-1991,:,i,j]=[float(v)*d if float(v)>=0 else np.nan for v,d in zip(r[4:16],MD)]
print('holes',np.isnan(P).mean())
def fill(a):
    i=nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True);return a[tuple(i)]
I,J=np.meshgrid((lat-6.5)/.5,(lon-68.125)/.625,indexing='ij');up=lambda a:nd.map_coordinates(fill(a),[I,J],order=1,mode='nearest')
np.save(B+'power.npy',np.stack([[up(P[k,m]) for m in range(12)] for k in range(35)]).astype('f4'))
Q=np.load(B+'power.npy');M=A[:,5:9].sum(1);N=np.nanmean(M[:30],0);q=Q[:,5:9].sum(1);n=q[:30].mean(0);land=~np.isnan(N)
rI=np.stack([nd.gaussian_filter(fill(m/np.maximum(N,20)),1.2) for m in M]);rP=q/np.maximum(n,20)
L=np.log(rI/rP)[:,land];print('cells',land.sum(),'log ratio sd',L.std(),'quantiles',np.quantile(L,[.001,.01,.05,.5,.95,.99,.999]).round(2))
c=np.corrcoef(rI[:,land].ravel(),rP[:,land].ravel())[0,1];print('corr of the shares',c.round(3))
for k,y in enumerate(yy):
    l=np.log(rI[k]/rP[k])[land];print(y,'above x1.7',(l>np.log(1.7)).sum(),'above x2',(l>np.log(2)).sum(),'above x2.5',(l>np.log(2.5)).sum(),'below /1.7',(l<-np.log(1.7)).sum(),'below /2',(l<-np.log(2)).sum(),'below /2.5',(l<-np.log(2.5)).sum(),'corr',np.corrcoef(rI[k][land],rP[k][land])[0,1].round(2))

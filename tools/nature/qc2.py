import numpy as np,sys,warnings;warnings.filterwarnings('ignore')
from scipy import ndimage as nd
from shapely import contains_xy
B='work/more/';sys.path[:0]=['tools/development']
from topo import feats
Z={a['i']:g for a,g in feats('work/local.json')}
z=np.load(B+'rain.npz');A=z['A'].astype(float);yy=list(z['y']);lat=6.5+.25*np.arange(129);lon=66.5+.25*np.arange(135);LO,LA=np.meshgrid(lon,lat)
Q=np.load(B+'power.npy').astype(float);M=A[:,5:9].sum(1);N=np.nanmedian(M,0);land=~np.isnan(N);q=Q[:,5:9].sum(1)
def fill(a):
    i=nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True);return a[tuple(i)]
# shares of the median year; the surroundings: median of the ring between 1.5 and 3.5 degrees over land
r=np.stack([nd.gaussian_filter(fill(m/np.maximum(N,20)),1.) for m in M]);rad=14;yy_,xx_=np.mgrid[-rad:rad+1,-rad:rad+1];d=np.hypot(yy_,xx_);ring=(d<=14)&(d>=6)
def ringmed(a):
    b=np.where(land,a,np.nan);o=np.full(a.shape,np.nan);p=np.pad(b,rad,constant_values=np.nan)
    ii,jj=np.where(land);W=np.stack([p[i:i+2*rad+1,j:j+2*rad+1][ring] for i,j in zip(ii,jj)]);o[ii,jj]=np.nanmedian(W,1);return o
np.save(B+'ring.npy',np.stack([ringmed(k) for k in r]));R=np.load(B+'ring.npy')
# the same for NASA against a running median of 11 years, so that its slow drift does not matter
qm=np.stack([np.median(q[max(0,min(24,k-5)):max(0,min(24,k-5))+11],0) for k in range(35)]);p=q/np.maximum(qm,20)
np.savez_compressed(B+'qc.npz',r=r,R=R,p=p)
F=r/R
for i,y in [('d-mh-pune',2005),('d-mh-satara',2005),('d-tn-tirunelveli',2011),('d-tn-karur',2011),('d-tn-madurai',2011),('d-gj-amreli',2011),('d-gj-morbi',2011),('d-gj-rajkot',2011),('d-rj-hanumangarh',2011),('d-ka-dharwad',2012),('d-gj-devbhumi-dwarka',2020),('d-rj-pratapgarh',2019),('d-hr-fatehabad',1995),('d-rj-sri-ganganagar',2025),('d-rj-jaisalmer',2024),('d-jk-reasi',2025),('d-jk-kathua',2025),('d-rj-dausa',2024),('d-ka-bengaluru-urban',2022),('d-ml-east-khasi-hills',2012),('d-ml-east-khasi-hills',2011),('d-ml-east-khasi-hills',2006),('d-rj-jaisalmer',2002),('d-mh-pune',2015),('d-mh-pune',2003)]:
    k=contains_xy(Z[i],LO,LA)&land;t=yy.index(y);print(i,y,'IMD share %.2f'%np.nanmean(r[t][k]),'ring %.2f'%np.nanmean(R[t][k]),'NASA %.2f'%np.nanmean(p[t][k]))

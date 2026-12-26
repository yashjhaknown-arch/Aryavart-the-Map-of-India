# the same for Bihar: council heads of 2016 and 2021 to the villages -> out/v2.pkl
import sys,pickle,collections,pandas as pd,time,re,importlib.util
from multiprocessing import Pool
B=sys.argv[1];D=B+'/dl/';T=time.time()
sp=importlib.util.spec_from_file_location('v1','../tools/villages/v1.py');v1=importlib.util.module_from_spec(sp);sys.modules['v1']=v1;sp.loader.exec_module(v1);rom,nz=v1.rom,v1.nz
BR={'अररिया':'Araria','अरवल':'Arwal','औरंगाबाद':'Aurangabad','कटिहार':'Katihar','किशनगंज':'Kishanganj','कैमूर':'Kaimur (bhabua)','खगड़िया':'Khagaria','गया':'Gaya','गोपालगंज':'Gopalganj','जमुई':'Jamui','जहानाबाद':'Jehanabad','दरभंगा':'Darbhanga','नवादा':'Nawada','नालन्दा':'Nalanda','पटना':'Patna','पश्चिम चम्पारण':'Pashchim Champaran','पूर्णिया':'Purnia','पूर्वी चम्पारण':'Purba Champaran','बक्सर':'Buxar','बाँका':'Banka','बेगूसराय':'Begusarai','भागलपुर':'Bhagalpur','भोजपुर':'Bhojpur','मधुबनी':'Madhubani','मधेपुरा':'Madhepura','मुंगेर':'Munger','मुजफ्फरपुर':'Muzaffarpur','रोहतास':'Rohtas','लखीसराय':'Lakhisarai','वैशाली':'Vaishali','शिवहर':'Sheohar','शेखपुरा':'Sheikhpura','समस्तीपुर':'Samastipur','सहरसा':'Saharsa','सारण':'Saran','सिवान':'Siwan','सीतामढ़ी':'Sitamarhi','सुपौल':'Supaul'}
if __name__=='__main__':
  from rapidfuzz import process,fuzz
  E=D+'in-rolls__local_elections_bihar/data/release/'
  se=pd.read_parquet(E+'2021/seats.parquet');se=se[se.post_id!=2]
  K=list(set(BR.values()));bd={d:process.extractOne(rom(d),[k.lower() for k in K]) for d in se.district.unique()};BN={nz(k):v for k,v in BR.items()}
  dm={d:BN.get(nz(d)) or K[bd[d][2]] for d in se.district.unique()};print({d:v for d,v in dm.items() if nz(d) not in BN},len(set(dm.values())))
  tr=pd.read_parquet(E+'linkage/place_transliterations.parquet');tr=dict(zip(tr.native.map(nz),tr.latin))
  lk=pd.read_parquet(E+'linkage/mukhiya_2016_2021.parquet').set_index('unit_id_2021')
  wi=pd.read_parquet(E+'2021/winners.parquet');wi=wi[wi.post_id!=2].drop_duplicates(['post_id','unit_id']).set_index(['post_id','unit_id'])
  ca=pd.read_parquet(E+'2021/candidates.parquet',columns=['post_id','unit_id','candidate_name','votes','elected']);ca=ca[ca.post_id!=2].sort_values('votes',ascending=False)
  CG={k:[(str(a).strip(),v,e) for a,v,e in zip(g.candidate_name,g.votes,g.elected)] for k,g in ca.groupby(['post_id','unit_id'],sort=False)};print('cands',time.time()-T)
  w16=pd.read_parquet(E+'2016/winners.parquet');w16=w16[w16.office=='mukhiya'];w16={(a,b,c):[n,v] for a,b,c,n,v in zip(w16.district_code,w16.block_code,w16.unit_code,w16.candidate_name,w16.votes)}
  dW=wi.winner_name.to_dict();dB=wi.winner_basis.to_dict()
  def res(p,u):
    n=dW.get((p,u));C=CG.get((p,u),[]);
    if n is None: return None
    n=str(n).strip();v=next((c[1] for c in C if c[2]==True),None);r=next((c for c in C if c[2]!=True and v is not None and c[1]==c[1]),None)
    return dict(w=n,v=None if v is None or v!=v else int(v),r=None if not r else [r[0],int(r[1])],n=len(C),s=int(sum(c[1] for c in C if c[1]==c[1] and c[1] is not None)))
  W=collections.defaultdict(list);wd=collections.defaultdict(list)
  for q in se[se.post_id==1].itertuples(): wd[q.panchayat_id].append((int(q.seat_no) if q.seat_no==q.seat_no else 0,res(1,q.unit_id)))
  tf=pd.read_parquet(E+'2021/term_feed_reservations.parquet');tf=tf[tf.post_id==3];tf=dict(zip(tf.unit_id,tf.reserved_raw))
  sar={q.panchayat_id:res(4,q.unit_id) for q in se[se.post_id==4].itertuples()}
  for q in se[se.post_id==3].itertuples():
    x=dict(res=tf.get(q.unit_id),lat=[tr.get(nz(q.panchayat),'') or rom(q.panchayat),rom(q.panchayat)],h=nz(q.panchayat),b=nz(q.block),r21=res(3,q.unit_id),sar=sar.get(q.panchayat_id),wards=sorted(wd[q.panchayat_id],key=lambda z:z[0]))
    if q.unit_id in lk.index:
      l=lk.loc[q.unit_id];l=l.iloc[0] if hasattr(l,'iloc') and l.ndim>1 else l;x['o']=w16.get((l.district_code,l.block_code,l.unit_code));x['lat'].append(str(l.gp_2016))
    W[('br',dm[q.district])].append(x)
  O=collections.defaultdict(list)
  for q in se[se.post_id.isin([5,6])].itertuples(): O[dm[q.district]].append((q.post_id,nz(q.block) if q.block==q.block else '',int(q.seat_no) if q.seat_no==q.seat_no else 0,res(q.post_id,q.unit_id)))
  Gs,_=pickle.load(open(B+'/out/v1a.pkl','rb'));print('built',time.time()-T)
  with Pool(4) as p: R=dict(p.map(v1.one,[(k,W[k],Gs.get(k,[])) for k in sorted(W)],chunksize=1))
  t=sum(map(len,W.values()));m=sum(map(len,R.values()));print('BR linked',m,'of',t,m/t,'with 2016',sum(1 for L in W.values() for x in L if x.get('o')))
  print(sorted([(k[1],len(W[k]),len(Gs.get(k,[])),round(len(R[k])/len(W[k]),2)) for k in W],key=lambda x:x[3])[:10]);x=W[('br','Patna')][50];x['wards']=x['wards'][:3];print(x)
  pickle.dump((dict(W),R,dict(O)),open(B+'/out/v2.pkl','wb'));print(time.time()-T)

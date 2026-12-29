# which seats of a set are still without a usable sheet, and why
import pickle,os,re,glob,pymupdf,sys
pymupdf.TOOLS.mupdf_display_errors(False);B='work/'
MAP={'br10':'br2010v','br14':'br2014','br15':'br2015v','br20':'br2020v','br25':'br2025v','dl15v':'dl2015v','kl14':'kl2014','kl16v':'kl2016v','ml13v':'ml2013v','mn12':'mn2012v','mn14':'mn2014','mn17':'mn2017v','od19v':'od2019v','pb17v':'pb2017v','rj09':'rj2009','tn09':'tn2009','tn11v':'tn2011v','tn16v':'tn2016v','tn21v':'tn2021v','uk09':'uk2009','uk14':'uk2014','uk17v':'uk2017v','wb14':'wb2014','wb16v':'wb2016v','kl09':'kl2009','kl11':'kl2011v','kl26':'kl2026v','ap09v':'ap2009v','ap09':'ap2009','hr14v':'hr2014v','hr09v':'hr2009v','br09':'br2009'}
for k,r in MAP.items():
    d=B+'b14/f/'+k
    if not os.path.isdir(d) or not os.path.exists(B+f'booth/raw/{r}.pkl'):print(k,'-');continue
    have={int(x['n'].split('|')[-1]) for x in pickle.load(open(B+f'booth/raw/{r}.pkl','rb')) if re.search(r'\|\d+$',x['n'])}
    F={}
    for f in glob.glob(d+'/*.pdf'):
        m=re.search(r'(\d+)\.pdf$',f)
        if m:F[int(m[1])]=f
    L=[]
    for n in sorted(set(F)-have):
        try:x=pymupdf.open(F[n]);t=sum(len(p.get_text()) for p in x);L.append(f'{n}:{len(x)}{"t" if t/max(1,len(x))>300 else "s"}')
        except Exception:L.append(f'{n}:x')
    print(k,'files',len(F),'seats',len(have),'not used',len(L),' '.join(L)[:420])

# Lok Sabha and state election held on one day: the votes of the parties in a segment have to look alike. If two parties fit better the other way round, the columns were taken for each other.
import pickle,sys,re,json,collections,numpy as np
sys.path.insert(0,'work/b14')
import off
AP=json.load(open('work/booth/acpoly.json'))
W=[('TDP',('telugu desam','tdp')),('YSRCP',('ysr','yuvajana')),('INC',('indian national congress','inc')),('PRAP',('praja rajyam','prap')),('TRS',('telangana rashtra','trs','bharat rashtra')),('BJP',('bharatiya janata','bjp')),('AIMIM',('majlis','aimim')),('CPI',('communist party of india','cpi')),('LSP',('lok satta','lsp')),('BJD',('biju',)),('SDF',('sikkim democratic',)),('SKM',('sikkim krantikari',)),('NCP',('nationalist congress',)),('BSP',('bahujan samaj',))]
def P(c):
    s=re.sub(r'[^a-z ]','',c[1].lower())
    return next((k for k,v in W if any(q in s if len(q)>4 else q==s for q in v)),None)
def go(raw,state,yr,shift,st):
    LS={int(i[3:]):c for i,n,c,*_ in AP if i[:3]==st+'-'};R=pickle.load(open(f'work/booth/raw/{raw}.pkl','rb'));G=collections.defaultdict(list)
    for x in R:
        n=int(x['n'].split('|')[1]);O=off.AE.get((state,yr,n+shift,'0'))
        if not O:continue
        V=np.array(x['v'],float).sum(0);T=sum(c[2] for c in O);v={P(c):V[i]/V.sum() for i,c in enumerate(x['c']) if P(c)};o=collections.Counter()
        for c in O:o[c[1] if c[1]!='YSRC' else 'YSRCP']+=c[2]/T
        G[LS[n]].append((n,v,o))
    t=[]
    for g,L in sorted(G.items()):
        p=[q for q in L[0][1] if all(q in v and o.get(q,0)>0 for _,v,o in L)]
        for i in range(len(p)):
            for j in range(i):
                a,b=p[i],p[j];s=np.mean([abs(v[a]-o[a])+abs(v[b]-o[b]) for _,v,o in L]);w=np.mean([abs(v[a]-o[b])+abs(v[b]-o[a]) for _,v,o in L]);t.append(1)
                if w<s+.02 and max(np.mean([v[a] for _,v,o in L]),np.mean([v[b] for _,v,o in L]))>.06:print('  ',raw,'seat',g,a,b,len(L),'as is %.3f swapped %.3f'%(s,w),[(n,round(float(v[a]),2),round(float(o[a]),2),round(float(v[b]),2),round(float(o[b]),2)) for n,v,o in L][:4])
    print(raw,'seats',len(G),'pairs',len(t))
if __name__=='__main__':
    go('ap2014','Andhra_Pradesh',2014,0,'ap');go('ap2009','Andhra_Pradesh',2009,119,'ap');go('ts2009','Andhra_Pradesh',2009,0,'ts');go('sk2014','Sikkim',2014,0,'sk');go('sk2009','Sikkim',2009,0,'sk')

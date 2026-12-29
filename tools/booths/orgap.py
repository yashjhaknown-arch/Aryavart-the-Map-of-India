# Lok Sabha 2014, Andhra Pradesh: booths of the seats that were missing or thin here, from Orgpedia's tables (columns named with candidate and party) → records for booth/raw/bk3/ap2014.pkl
import csv,sys,pickle,re,difflib,numpy as np,json
S='work/';sys.path.insert(0,S+'b14');import off
f=S+'booth/raw/bk3/ap2014.pkl';R=pickle.load(open(f,'rb'));H={int(x['n'].split('|')[1]):x for x in R if re.search(r'\|\d+$',x['n'])}
AC=json.load(open(S+'booth/site.json'));M=json.load(open(S+'booth/map2_b14.json'));LS={}
for k,v in M.items():
    if k.startswith('2014|ap|') and v.get('ac'):LS[int(v['ac'].split('-')[1])]=v['pc']
nm=lambda s:re.sub(r'[^a-z]','',s.lower())
print('have',len(H),list(R[0]['c'][:3]),R[0]['b'][:1],R[0]['t'] if 't' in R[0] else '')
J=json.load(open(S+'booth/site.json'));LS.update({int(i.split('-')[1]):l for i,l in {i:'ap-ls-'+str(c) for i,n,c,d,_ in json.load(open(S+'booth/acpoly.json')) if i.startswith('ap-')}.items()})
new={}
for n in(137,201,226,281,292,138,141,144,271):
    a=n-119;D=list(csv.DictReader(open(S+f'n75/dl/orgap/{n}.csv')));cols=[c for c in D[0] if re.search(r'\([^()]*(\([^()]*\))?[^()]*\)$',c) and c not in('valid_votes',)]
    pc=LS.get(a);o=[]
    g=17+int(pc.split('-')[-1]) if pc else None;of=[c for c in off.GE.get(('Andhra_Pradesh',2014,g,'0'),[]) if c[1]!='NOTA']
    print(n,a,pc,len(D),'columns',len([c for c in cols if 'NOTA' not in c]),'official',len(of))
    m={};cc=[c for c in cols if 'NOTA' not in c.upper()]
    P=sorted(((difflib.SequenceMatcher(None,nm(re.sub(r'\(([^()]*(\([^()]*\))?[^()]*)\)$','',c)),nm(x[0])).ratio()+(.25 if nm(re.search(r'\(([^()]*(\([^()]*\))?[^()]*)\)$',c)[1])[:3]==nm(x[1])[:3] else 0),c,i) for c in cc for i,x in enumerate(of)),reverse=True)
    for r,c,i in P:
        if c in m or i in m.values() or r<.6:continue
        m[c]=i
    V=[];B=[]
    for d in D:
        if d['adds_up']!='1' or not d['valid_votes'].isdigit():continue
        try:v=[int(d[c] or 0) for c in cc]
        except ValueError:continue
        V.append(v);B.append((d['station'],re.sub(r'^[\d A-Z]*\|\s*','',d['station_as_printed']) if '|' in d['station_as_printed'] else ''))
    V=np.array(V);left=[(c[:26],int(V[:,j].sum())) for j,c in enumerate(cc) if c not in m]
    print('   rows',len(V),'of',len(D),'here now',len(H[a]['b']) if a in H else 0,'votes',int(V.sum()),'not matched',left,'top',[(of[m[c]][0][:14],of[m[c]][1],int(V[:,j].sum())) for j,c in sorted(enumerate(cc),key=lambda t:-V[:,t[0]].sum())[:3] if c in m])
    new[a]=(B,V,cc,m,of)
pickle.dump(new,open(S+'n75/orgap.pkl','wb'))

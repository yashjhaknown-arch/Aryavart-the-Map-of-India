# voters of 2024, outline check, 1991-2013 figures, party tables, today's seats -> data/seat24.json, data/hist.json, data/hista.json, data/trend.json, api/v1/*.csv
import pickle,json,csv,os,sys,math,collections,numpy as np,shapely
R='./';O=R+'api/v1/';B='work/'
src=open('code/api1.py').read();exec(src.split("def clean")[0]);S=pickle.load(open('site2.pkl','rb'));per=json.loads(json.dumps({}))
A,P,hs,LK=pickle.load(open('api1.pkl','rb'));PER={lv:{} for lv in('ac','pc')}
for lv,L in(('ac',A),('pc',P)):
    for x in L:PER[lv][x['sc']]=max(PER[lv].get(x['sc'],0),x['f'])
reg=pickle.load(open('reg24.pkl','rb'));ins=pickle.load(open('inside.pkl','rb'));W=lambda f,o:open(R+f,'w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False,separators=(',',':')))
v={i:(reg.get(i) or [0]*6)+[ins.get(i,(0,0,0))[0],round(100*ins.get(i,(0,0,0))[2])] for i in ac}
ls=collections.defaultdict(lambda:[0]*6);n=collections.Counter()
for i,p in ac.items():
    if i in reg and p.get('c'):
        k=i.split('-')[0]+'-ls-'+str(p['c']);n[k]+=1
        for j in range(6):ls[k][j]+=reg[i][j]
full=collections.Counter(i.split('-')[0]+'-ls-'+str(p['c']) for i,p in ac.items() if p.get('c') and i!='sk-32')
v.update({k:x+[0,0] for k,x in ls.items() if n[k]==full[k]});print('ls with voters',sum(1 for k in ls if n[k]==full[k]))
W('data/seat24.json',{'f':PER,'v':v})
def wr(f,h,rows):
    with open(O+f,'w',newline='',encoding='utf-8') as fh:w=csv.writer(fh,lineterminator='\n');w.writerow(h);w.writerows(rows)
    print(f,len(rows),os.path.getsize(O+f))
wr('voters-2024.csv','site_id,seat_name,men,women,third_gender,service_voters_included,registered_voters,votes_on_machines,source,confidence'.split(','),[[i,(ac.get(i) or pc.get(i))['n'],*x[:6],'ECI report 15 of the Lok Sabha election 2024','official' if i in ac else 'official, added up by us'] for i,x in v.items() if x[4]])
G,pr=pickle.load(open(B+'out12/acgeo_e.pkl','rb'));cen={}
for g,p in zip(G,pr):c=g.representative_point();cen[p['i']]=(round(c.x,4),round(c.y,4),round(sum(q.area for q in shapely.get_parts(g))*111.32**2*math.cos(math.radians(c.y))))
gl=collections.defaultdict(list)
for g,p in zip(G,pr):gl[p['i'].split('-')[0]+'-ls-'+str(p.get('c'))].append(g)
rows=[]
for lv,D in(('pc',pc),('ac',ac)):
    for i,p in D.items():
        s=i.split('-')[0];no=int(i.split('-')[-1]);sid=f"{lv.upper()}-{s.upper()}-{PER[lv].get(s,2009)}-{no:03d}";rec=next((r for r in S[('ls-' if lv=='pc' else '')+s] if r[0]==no),None);e=rec[2][-1] if rec and rec[2] else None
        c=cen.get(i) if lv=='ac' else None
        if lv=='pc' and gl.get(i):g=shapely.union_all(shapely.make_valid(np.array(gl[i])));q=g.representative_point();c=(round(q.x,4),round(q.y,4),round(g.area*111.32**2*math.cos(math.radians(q.y))))
        x=v.get(i,[0]*8);q=x[7] if x[6]>=15 else ''
        rows.append([sid,i,'Lok Sabha' if lv=='pc' else 'assembly',s,SN[s],no,p['n'],{'SC':'Scheduled Castes','ST':'Scheduled Tribes'}.get(p['t'],''),'' if lv=='pc' else f"PC-{s.upper()}-{PER['pc'].get(s,2009)}-{p['c']:03d}" if p.get('c') else '',p.get('d',''),p.get('p',''),*(c or ('','','')),x[4] or '',e[0] if e else '',e[11][0][0] if e else '',e[11][0][1] if e else '',q,'checked against polling places' if q!='' and q>=80 else 'weaker fit, border approximate' if q!='' else 'not testable',f'https://yashjhaknown-arch.github.io/Aryavart-the-Map-of-India/#{i}'])
wr('constituencies.csv','seat_id,site_id,level,state_code,state,seat_no,seat_name,reserved_for,lok_sabha_seat_id,district,people_2011,longitude,latitude,area_km2,registered_voters_2024,latest_election,winner,winner_party,polling_places_within_500m_pct,outline_confidence,page'.split(','),rows)
print([r for r in rows if r[1] in('up-39','dn-ls-2')]);print(collections.Counter(r[-2] for r in rows if r[2]=='assembly'))
# party tables
T=json.load(open('trend.json'));W('data/trend.json',T)
pr2=[]
for lv,D in T.items():
    for s,E in D.items():
        for e in E:
            for q,(a,b,f) in e[10].items():pr2.append(['assembly' if lv=='ac' else 'Lok Sabha',s,'India' if s=='in' else SN.get(s,s),e[0],e[1] or '',q,a,b,f,e[2]])
wr('party-results.csv','level,state_code,state,year,month,party,seats_won,vote_pct,seats_fought,seats_in_all'.split(','),pr2)
wr('elections.csv','level,state_code,state,year,month,seats,turnout_pct,median_margin_pct,seats_won_by_under_5_pct,candidates,women_candidates,women_elected,registered_voters'.split(','),[['assembly' if lv=='ac' else 'Lok Sabha',s,'India' if s=='in' else SN.get(s,s),e[0],e[1] or '',e[2],e[3] or '',e[4],e[5],e[6],e[7] if e[7]>=0 else '',e[8] if e[8]>=0 else '',e[9]] for lv,D in T.items() for s,E in D.items() for e in E])
# 1991 to 2013
H=pickle.load(open('hist.pkl','rb'));KK=['p','l','lf','cx','sc','st','wf','fa','j','co','po'];YY={'j':[1998,2005,2013],'co':[2012],'po':[2012]}
dn={}
import glob
loc=json.load(open(R+'data/local.json'));
for g in list(loc['objects'].values())[0]['geometries']:dn[g['properties']['i']]=g['properties']['n']
def num(k,x):
    x=float(x)
    if not math.isfinite(x):return None
    return int(round(x,-2)) if k=='p' and x>1e4 else int(round(x)) if k in('p','cx','co','j') else round(x,1)
def tab(ix,o):return {u:[num(k,np.asarray(vv,float)[n]) for k in KK for vv in o[k]] for n,u in enumerate(ix)}
cols=[[k,y] for k in KK for y in YY.get(k,[1991,2001,2011])];big={}
for lv in('in','st','lo','ls'):big.update(tab(*H[lv]))
W('data/hist.json',{'c':cols,'u':big});W('data/hista.json',{'u':tab(*H['ac'])})
LB={'p':'people','l':'literacy_pct','lf':'women_literacy_pct','cx':'girls_per_1000_boys_0_to_6','sc':'scheduled_castes_pct','st':'scheduled_tribes_pct','wf':'women_who_work_pct','fa':'main_workers_in_farming_pct','j':'jobs_outside_farming_per_1000_people','co':'village_spending_per_head_rs_a_year','po':'village_poverty_pct'}
nm=lambda u:'India' if u=='in' else SN.get(u) or dn.get(u) or (pc.get(u) or ac.get(u) or {}).get('n','')
rows=[]
for lv,t in(('India','in'),('state','st'),('district','lo'),('Lok Sabha seat','ls'),('assembly seat','ac')):
    for u,x in tab(*H[t]).items():rows.append([lv,u,nm(u)]+['' if q is None else q for q in x])
wr('census-1991-2011.csv',['level','site_id','name']+[f'{LB[k]}_{y}' for k,y in cols],rows);print([r[:9] for r in rows[:2]+rows[40:42]])
for f in('seat24','hist','hista','trend'):print(f,os.path.getsize(R+f'data/{f}.json'))

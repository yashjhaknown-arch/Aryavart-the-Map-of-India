# list of the open tables, their columns and a guide -> api/v1/index.json, api/v1/README.md; and the figures of every place
import os,csv,json,glob
R='./';O=R+'api/v1/'
CC='CC BY-NC-SA 4.0 (SHRUG)';TC='free for non-commercial use, name TCPD and the Election Commission'
F=[('Elections',[('constituencies.csv','All 4,666 seats of today','Number, name, reservation, district, middle point, area, voters of 2024, latest winner and the check of the outline.','b','free to use, name the source'),
 ('constituencies-historical.csv','Seats of every period since 1952','Each seat of each set of borders with its lasting number and the seats of today it lives on in.','d',TC),
 ('lok-sabha-results.csv','Lok Sabha results, 1952 to 2026','One row for each contest, by-elections too: voters, votes, turnout, the first three candidates and the margin.','b',TC),
 ('elections.csv','Every election added up','Turnout, middle margin, close seats, candidates and women elected, by state and year.','b',TC),
 ('party-results.csv','Party results','Seats, share of votes and seats fought of each party in each election.','b',TC),
 ('voters-2024.csv','Voters by seat, 2024','Men, women, third gender and votes on the machines, for assembly seats and Lok Sabha seats.','a','Election Commission of India')]),
 ('People and places',[('census-1991-2011.csv','1991, 2001 and 2011 on today’s borders','Reading, women at work, farming, jobs and more for India, states, districts and seats.','d',CC),
 ('indicators-districts.csv','All figures of the districts','Every measure the atlas shows, for 752 districts, the states and India.','b',CC),
 ('indicators-lok-sabha.csv','All figures of the Lok Sabha seats','The same measures for the 543 seats.','d',CC),
 ('indicators-columns.csv','What the columns of the two tables above mean','Full name, unit, subject and time of every measure.','b','free to use'),
 ('district-history.csv','Districts since 1951','For each district of today, the districts it was part of at each census.','b','CC BY 4.0, Jolad, Singh and Kalra')])]
COL={'seat_id':'lasting number: level, state, first general election of this set of seats, number','site_id':'address of the place on the site, after the #','margin_pct':'first minus second, in % of valid votes','turnout_pct':'% of registered voters who voted','confidence':'how sure the row is','link':'how the seats of today were found: same seat, by area, by name, none found','polling_places_within_500m_pct':'% of the Commission’s polling places of April 2017 inside the outline or within 500 m of it'}
rd=lambda p:next(csv.reader(open(p,encoding='utf-8')));cnt=lambda p:sum(1 for _ in csv.reader(open(p,encoding='utf-8')))-1
out={'name':'Aryavart open data','version':'v1','updated':'2026-12-29','site':'https://yashjhaknown-arch.github.io/Aryavart-the-Map-of-India/','labels':{'a':'Official record','b':'Official figures, through tables made by others','c':'Open map, press or Wikipedia','d':'Partly an estimate'},'groups':[],'assembly':[]}
for t,L in F:out['groups'].append({'title':t,'files':[dict(path=p,title=a,about=b,grade=g,licence=l,rows=cnt(O+p),bytes=os.path.getsize(O+p),columns=rd(O+p)) for p,a,b,g,l in L if os.path.exists(O+p)]})
OLD={'madras-until-1968':'Madras until 1968','mysore-until-1973':'Mysore until 1973'}
import re
src=open('work/last/code/api1.py').read()
for f in sorted(glob.glob(O+'assembly-results/*.csv')):
    k=os.path.basename(f)[:-4];r=list(csv.reader(open(f,encoding='utf-8')))[1:];y=sorted(int(x[3]) for x in r);out['assembly'].append(dict(path='assembly-results/'+k+'.csv',title=f"{r[0][2]}, {y[0]} to {y[-1]}" if y[0]!=y[-1] else f"{r[0][2]}, {y[0]}",rows=len(r),bytes=os.path.getsize(f)))
out['assembly'].sort(key=lambda a:a['title']);out['assembly_columns']=rd(sorted(glob.glob(O+'assembly-results/*.csv'))[0])
json.dump(out,open(O+'index.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
B=out['site']+'api/v1/'
md=f'''# Aryavart open data, version 1

Plain tables (CSV, UTF-8) at fixed addresses. No key, no sign-in, readable from any website.
Start with [`index.json`]({B}index.json): it lists every table with its columns, rows, size, licence and label.

## Labels
| label | meaning |
|---|---|
| a | Official record: taken from the office that counted or measured it |
| b | Official figures, through tables made by others: typed or read by researchers, slips are possible |
| c | Open map, press or Wikipedia: good for orientation |
| d | Partly an estimate: something was worked out for this atlas; the text says how |

## Tables
'''
for g in out['groups']:
    md+=f"\n### {g['title']}\n"
    for f in g['files']:
        md+=f"\n**{f['title']}** (`{f['path']}`, {f['rows']:,} rows, label {f['grade']}, {f['licence']})  \n{f['about']}  \nColumns: "+(', '.join(f'`{c}`' for c in f['columns']) if len(f['columns'])<60 else f"{len(f['columns'])} columns, named in the first two rows")+'\n'
md+=f"\n### Assembly results\n\nOne table for each state in `assembly-results/`, {sum(a['rows'] for a in out['assembly']):,} contests in all, the same columns as the Lok Sabha results.\n\n## What the columns mean\n\n"+'\n'.join(f'- `{k}`: {v}' for k,v in COL.items())+f'''

## Lasting numbers of seats
`AC-UP-1974-123` is assembly seat (AC; PC is Lok Sabha) 123 of Uttar Pradesh in the set of seats first used in the general election of 1974.
A new set begins when the borders were redrawn or the seats renumbered. Codes in capitals such as MD (Madras) belong to former states.
Links to seats of today: *same seat*; *by area*, measured by overlaying the maps of 1976 and today; *by name* for older seats without a map, which is less certain.

## Corrections made before publishing
- Election results: 16 impossible numbers of voters were set to unknown, 9 votes of "-1" to 0, 11 by-election rows with unnamed candidates were left out, and two results stored under the wrong seat were moved (Banka 2010, Rejinagar 2013).
- All 542 contested Lok Sabha seats of 2024 agree to the vote with report 33 of the Election Commission. Surat was not contested.

## Repeat it
```python
import pandas as pd
base = "{B}"
# middle winning margin of every assembly election in Uttar Pradesh
up = pd.read_csv(base + "assembly-results/up.csv")
print(up[up.by_election == 0].groupby("year").margin_pct.median())
# does reading go together with women at work? (districts, 2011)
c = pd.read_csv(base + "census-1991-2011.csv")
d = c[c.level == "district"]
print(d[["women_literacy_pct_2011", "women_who_work_pct_2011"]].corr())
```
The programs that made the tables are in the folder `tools/research` of the repository.

## Not included
Voters by booth, gender and age are not published as open data. Names of voters are never part of this data.
'''
open(O+'README.md','w',encoding='utf-8').write(md);print(json.dumps(out)[:300],len(out['assembly']))

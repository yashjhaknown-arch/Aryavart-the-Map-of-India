# bank accounts by state from the scheme's own page (Jan Dhan) -> out/pmjdy.json
import re,html,json
s=open('dl6/pj1.html',errors='ignore').read();d=re.search(r'Report as on (\d+/\d+/\d+)',re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',s)))[1];R={}
for tr in re.findall(r'<tr.*?</tr>',s,re.S):
  c=[re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',x))).strip() for x in re.findall(r'<t[dh].*?</t[dh]>',tr,re.S)]
  if len(c)==7 and re.match(r'^\d+$',c[0]): R[c[1]]=[int(c[2].replace(',','')),int(c[3].replace(',','')),int(c[4].replace(',','')),float(c[5].replace(',','')),int(c[6].replace(',',''))]
  elif len(c) in(6,7) and 'otal' in c[0]+c[1]: print(c)
print(d,len(R),sum(v[2] for v in R.values())/1e7,sum(v[3] for v in R.values()));print({k:v[2] for k,v in R.items()});json.dump(dict(d=d,R=R),open('out/pmjdy.json','w'))

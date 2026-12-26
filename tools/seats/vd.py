# one row for every village of the census directory (amenities 2011) -> out/vd.pkl
import json,glob,collections,pandas as pd
R=[];fs=collections.Counter()
for f in glob.glob('dl2/Praveen3214__india-village-explorer/data/d/*/*.js'):
  s=open(f).read();s=s[s.index(',')+1:s.rindex(')')];d=json.loads(s);fs[tuple(d['fields'])]+=1;R.append(pd.DataFrame(d['rows'],columns=d['fields']).assign(st=d['st'],dk=d['key']))
D=pd.concat(R);D.to_pickle('out/vd.pkl');print(len(D),len(fs),D.vlcode.nunique(),D['pop'].sum(),D.ur.value_counts().to_dict())
M=pd.read_pickle('out/w1.pkl');print('of the places on the map with a record',M.tv.isin(set(D.vlcode)).mean())

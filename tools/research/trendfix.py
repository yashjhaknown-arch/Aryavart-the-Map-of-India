# candidates' sex was not recorded in the tables of 1952 to 1955 and 1970 to 1972: women candidates there are unknown, not zero
import json,math
P='work/last/trend.json';T=json.load(open(P));n=0
for l in T:
    for s in T[l]:
        for e in T[l][s]:
            if (e[0]<=1955 or 1970<=e[0]<=1972) and 0<=e[7]<=2:e[7]=e[8]=-1;n+=1
json.dump(T,open(P,'w'),ensure_ascii=False,separators=(',',':'),allow_nan=False);print(n)

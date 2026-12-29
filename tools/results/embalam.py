# Embalam (Puducherry), 2011 and 2016: the older results table lacks the Congress candidate, who won in 2016. Names and votes from the final result sheets
# of the election office, https://ceopuducherry.py.gov.in/stationwise_votes_polled.php. Run in the site's folder: python3 tools/results/embalam.py
import sys;sys.path.insert(0,'tools/shared');import pk
T=pk.load('data/py.json');r=next(x for x in T if x[0]==21)
for e in r[2]:
    if e[0]==2011:e[7],e[9],e[10],e[11]=24893,round(100*24893/e[8],1),4,[['P. Rajavelu','AINRC',12933],['M. Candassamy','INC',11465],['N. Ethirajan','IND',351]]
    if e[0]==2016:e[7],e[9],e[10],e[11]=28668,round(100*28668/e[8],1),9,[['M. Candassamy','INC',18945],['Lakshmikandhan, U.','AINRC',7745],['Govindharasu, K.','ADMK',1193]]
pk.save('data/py.json',T)
H=pk.load('data/houses.json');P=H['p'];inc,ai=P.index('INC'),P.index('AINRC')
for h in H['py']:
    if h[0]==2016:
        d={h[i]:h[i+1] for i in range(2,len(h),2)}
        if d[inc]==14 and d[ai]==9:d[inc],d[ai]=15,8
        h[2:]=[x for k in sorted(d,key=lambda k:-d[k]) for x in(k,d[k])];print('2016',[(P[k],d[k]) for k in d],sum(d.values()))
pk.save('data/houses.json',H)
E=pk.load('data/held.json');inc=E['p'].index('INC')
for x in E['ac']['py']:
    if x[0]==21:x[x.index(116)+1]=inc;print(x)
pk.save('data/held.json',E)

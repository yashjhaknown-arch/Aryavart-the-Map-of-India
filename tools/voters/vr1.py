import json,statistics as st      # voter rolls before and after the revision of 2025-26, by seat
d=json.load(open('eci/d/india.74c42f7a6bc8.json'));L=json.load(open('eci/d/live.json'))['ac'];o=json.load(open('seats_dump.json'))
C=dict(zip('S01 S02 S03 S04 S05 S06 S07 S08 U08 S10 S11 S12 S13 S14 S15 S16 S17 S18 S19 S20 S21 S22 S23 S24 S25 S26 S27 S28 S29 U01 U02 U03 U05 U06 U07 U09'.split(),'ap ar as br ga gj hr hp jk ka kl mp mh mn ml mz nl od pb rj sk tn tr up wb cg jh uk ts an ch dn dl ld py la'.split()))
ids={a['i']:a for a in o['ac']};K=['ge2024','ssr2025','sirdraft','sirfinal','ssr2027']
T={}
for s in d['states']:
    c=C[s['code']]
    for r in s['rolls']:
        for a in r['ac']:T.setdefault((c,a[0]),{})[r['k']]=a[1:]
if __name__=='__main__':
    miss=[i for i in ids if (i.split('-')[0],int(i.split('-')[1])) not in T];print('atlas seats without rolls',len(miss),sorted({m.split('-')[0] for m in miss}))
    ex=[k for k in T if f'{k[0]}-{k[1]}' not in ids];print('rolls without atlas seat',ex)
    # step ratios
    for a,b in[('ge2024','ssr2025'),('ssr2025','sirdraft'),('sirdraft','sirfinal'),('sirfinal','ssr2027')]:
        by={}
        for k,v in T.items():
            if a in v and b in v and v[a][0]:by.setdefault(k[0],[]).append((v[b][0]/v[a][0],k[1],v[a][0],v[b][0],v[a][5],v[b][5]))
        for c,x in by.items():
            m=st.median(q[0] for q in x);bad=[q for q in x if abs(q[0]-m)>(.22 if b=='sirdraft' else .07)]
            if bad:print(a,'>',b,c,'median %.3f'%m,len(bad),[(q[1],'%.2f'%q[0],q[2],q[3],q[4],q[5]) for q in sorted(bad)[:9]])

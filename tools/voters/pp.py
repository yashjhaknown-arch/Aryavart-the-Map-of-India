import re,json      # adults by state, from the official population projections (pop/rep.txt is the text of the report)
t=open('pop/rep.txt').read()
P=dict(jk=(13896,7256,6640),hp=(7579,3843,3737),pb=(31318,16423,14895),hr=(31299,16529,14770),dl=(22540,11970,10570),rj=(83642,42803,40839),up=(242859,126327,116532),br=(132265,68645,63620),wb=(100522,51180,49342),jh=(40958,20934,20024),od=(47147,23692,23455),cg=(31211,15651,15560),mp=(89673,46157,43515),gj=(74086,38930,35156),mh=(129308,67292,62016),ap=(53709,26834,26874),ka=(68962,34987,33975),kl=(36207,17395,18812),tn=(77546,38654,38892),ch=(1267,681,586),uk=(11993,6152,5841),sk=(708,373,335),ar=(1604,824,781),nl=(2294,1182,1112),mn=(3311,1660,1652),mz=(1272,641,632),tr=(4260,2163,2097),ml=(3440,1721,1719),dn=(705+836,529+516,176+320),ga=(1599,804,794),ld=(70,36,34),py=(1757,829,928),an=(406,214,192),ts=(38636,19417,19219),la=(305,170,135))
P['as']=(36717,18661,18056)
if __name__=='__main__':
    print(len(P),'states, sum',sum(v[0] for v in P.values()),'India 1425908; bad',[k for k,v in P.items() if abs(v[0]-v[1]-v[2])>1])
    N=[('jk','JAMMU'),('hp','HIMACHAL'),('pb','PUNJAB'),('uk','UTTARAKHAND'),('hr','HARYANA'),('dl','NCT OF DELHI'),('rj','RAJASTHAN'),('up','UTTAR PRADESH'),('br','BIHAR'),('as','ASSAM'),('wb','WEST BENGAL'),('jh','JHARKHAND'),('od','ODISHA'),('cg','CHHATTISGARH'),('mp','MADHYA PRADESH'),('gj','GUJARAT'),('mh','MAHARASHTRA'),('ap','ANDHRA PRADESH'),('ka','KARNATAKA'),('kl','KERALA'),('tn','TAMIL NADU'),('ts','TELANGANA')]
    num=lambda s:int(re.sub(r'\D','',s))
    def rows(b):
        o={}
        for l in b.split('\n'):
            m=re.match(r'\s*(\d+\s*-\s*\d+|\d+\+|\d+|Total)\s+(.*)$',l)
            if m:
                q=[num(x) for x in re.findall(r'\d[\d,]*',m.group(2))];o.setdefault(m.group(1).replace(' ',''),q)
        return o
    marks=[m.start() for m in re.finditer(r'Projected Population By Age and Sex As on',t)];print(len(marks))
    secs=[t[a:(marks[i+1] if i+1<len(marks) else len(t))] for i,a in enumerate(marks)]
    A={}
    for s in secs[1:]:
        pass
    # the state's name stands in the first lines of each section; five-year tables have '80+'
    for s in secs:
        head=s[:400].upper();c=next((c for c,n in N if n in head),None);
        if not c or '80+' not in s:continue
        blocks=re.split(r'Person\s+Male\s+Female\s+Person',s)
        if len(blocks)<3:continue
        R=rows(blocks[2]);ks=['20-24','25-29','30-34','35-39','40-44','45-49','50-54','55-59','60-64','65-69','70-74','75-79','80+']
        g=[(R.get(k) or [0])[0] for k in ks];fifteen=(R.get('15-19') or [0])[0];low=[(R.get(k) or [0])[0] for k in('0-4','5-9','10-14')]
        A[c]=dict(a20=sum(g),a15=fifteen,tot=sum(g)+fifteen+sum(low),miss=[k for k,x in zip(ks,g) if not x])
    # ages 18 and 19 in 2026: second block of the single-year table
    for m in re.finditer(r'(?m)^\s*5\s+[\d.,]+\s',t):pass
    for c,n in N:
        a=A.get(c)
        print(c,a,P[c][0], 'diff',a and a['tot']-P[c][0], '18+ approx',a and round(a['a20']+.4*a['a15']))

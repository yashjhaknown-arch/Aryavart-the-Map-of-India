# reservation of rows where the source table had none: from the seat of today when the row belongs to today's set of seats, else "unknown"
import csv,glob
O='./api/v1/';C={r['seat_id']:r['reserved_for'] for r in csv.DictReader(open(O+'constituencies.csv',encoding='utf-8'))}
n=m=0;Y={}
for f in [O+'lok-sabha-results.csv',O+'constituencies-historical.csv']+glob.glob(O+'assembly-results/*.csv'):
    R=list(csv.reader(open(f,encoding='utf-8')));h=R[0];j=[i for i,c in enumerate(h) if 'reserv' in c][0];ch=0
    for r in R[1:]:
        if r[j] in('nan','NaN'):r[j]=C.get(r[0],'unknown');n+=1;m+=r[0] in C;ch=1;Y[(f[-14:],r[3][:4])]=Y.get((f[-14:],r[3][:4]),0)+1
    assert not any(v in('nan','NaN') for r in R for v in r),f
    if ch:csv.writer(open(f,'w',encoding='utf-8',newline=''),lineterminator='\n').writerows(R)
print(n,m,Y)

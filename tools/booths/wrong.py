# sheets that the sources filed under the wrong seat (found by dupe.py, settled by dup5.py and whose.py): takes them out of raw/
import pickle,re,os,sys
B='work/booth/raw/'
# whole sheet belongs to the seat named second
GONE={'ap2019':[('Ungutur','Polavaram'),('Palasa','Jaggayyapeta')],'cg2019':[('Navagarh','Bemetara'),('Beltara','Takhatpur'),('Arang','Abhanpur')],'dl2019':[('Ambedkar Nagar','Kalkaji')],'gj2019':[('Nadiad','Mahudha')],'ts2019':[('Narayanpet','Mahbubnagar')],'pb2019':[('Bholath','Phagwara')],'uk2019':[('Rajpur Road','Mussoorie')],'wb2019':[('Howrah Uttar','Howrah madhya')],'uk2009':[('Srinagar|38','Pauri|37')]}
# only the totals of the booths had been read, they stood there as the votes of one candidate
TOTALS={'hp2019':['Una','Nachan'],'mp2019':['Datia','Deotalab','Bahoriband','Berasia']}
# sheets that go round among neighbouring seats: filed under → belongs to
MOVED={'wb2024':{'Kulpi':'Mandirbazar','Mandirbazar':'Raidighi','Raidighi':'Kulpi'}}
# some rows of the first seat are rows of the second
ROWS={'ap2019':[('Visakhapatnam East','Gajuwaka',0),('Tekkali','Pathapatnam',0)],'gj2019':[('Dediapada','Jhagadia',0)],'pb2019':[('Baghapurana','Gidderbaha',1)]}
def run():
    import numpy as np
    for k in sorted(set(GONE)|set(ROWS)|set(TOTALS)|set(MOVED)):
        R=pickle.load(open(B+'bk2/'+k+'.pkl','rb'));D={x['n']:x for x in R};n0=sum(len(x['b']) for x in R)
        for a,b in GONE.get(k,[]):
            if a in D and b in D:
                A={tuple(map(int,v)) for v in D[b]['v']};c=sum(tuple(map(int,v)) in A for v in D[a]['v'])
                R.remove(D[a]);print(k,a,'removed',len(D[a]['b']),'booths,',c,'exactly as in',b)
        for a in TOTALS.get(k,[]):
            if a in D and np.array(D[a]['v']).shape[1]==1:R.remove(D[a]);print(k,a,'removed, totals only',len(D[a]['b']))
        if k in MOVED:
            N={a:D[a] for a in MOVED[k]}
            for a,b in MOVED[k].items():N[a]['n']=b
            print(k,'renamed',MOVED[k])
        for a,b,both in ROWS.get(k,[]):
            if a not in D or b not in D:continue
            va=[tuple(map(int,v)) for v in D[a]['v']];vb=[tuple(map(int,v)) for v in D[b]['v']]
            for x,mine,other in ((a,va,set(vb)),)+(((b,vb,set(va)),) if both else ()):
                keep=[i for i,v in enumerate(mine) if not(sum(v)>60 and v in other)]
                if len(keep)<len(mine):
                    q=D[x];q['b']=[q['b'][i] for i in keep];q['v']=q['v'][keep] if hasattr(q['v'],'shape') else [q['v'][i] for i in keep];print(k,x,'rows of',b if x==a else a,'removed',len(mine)-len(keep))
        pickle.dump(R,open(B+k+'.pkl','wb'),4);print('  ',k,n0,'→',sum(len(x['b']) for x in R))
if __name__=='__main__':run()

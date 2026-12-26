# city areas that carry the code of a neighbouring village or cantonment: (state, code, x, y) -> right code
RL={('ka','613040',77.566,12.899):'803162',('mh','802812',73.791,18.645):'802811',('up','800952',80.912,26.78):'800951',('mh','802813',73.851,18.524):'802814',('dl','800442',77.235,28.575):'800441',('dl','800442',77.18,28.533):'800441',('dl','800442',77.174,28.569):'800441',('up','800867',79.442,28.33):'800866',('pb','800250',74.906,31.603):'800252',('ts','578160',79.534,18.007):'802930'}
# people of the small places that lose their (wrong) area stay with the seat they vote in
KEEP={'802812':[('mh-204',1.)],'800952':[('up-175',1.)],'802813':[('mh-214',1.)],'800867':[('up-125',1.)],'800250':[('pb-16',1.)],'613040':[('ka-176',1.)]}
PEOPLE={'800441':11034555,'800442':257803,'800443':110351,'802998':344893} # Census 2011
# places without good stations of their own that must stand in the seat of their name
PUT={'800724':'up-52'}
def codes(st,tv,x,y):
    tv=list(map(str,tv));n=0
    for (s,c,a,b),new in RL.items():
        if s!=st:continue
        k=[i for i,q in enumerate(tv) if q==c and abs(x[i]-a)<.004 and abs(y[i]-b)<.004]
        assert len(k)==1,(s,c,k)
        tv[k[0]]=new;n+=1
    return tv,n
# Buxar district, where the station list is empty and the open map is wrong: blocks and councils as the Delimitation Order of 2008 names them
def force(st,U):
    import os,pickle;f=os.path.dirname(os.path.abspath(__file__))+'/out12/put.pkl';back={q:i for (s,q),i in pickle.load(open(f,'rb')).items() if s==st} if os.path.exists(f) else {}
    o={i:back[q] for i,q in enumerate(U.tv.values) if q in back}
    for i,q in enumerate(U.tv.values):
        if q in PUT and PUT[q][:2]==st:o[i]=PUT[q]
    if st=='br':
        for i,(d,s,g) in enumerate(zip(U.dt.values,U.sd.values,U.gp2.values)):
            if d!='Buxar':continue
            s,g=str(s).split('.')[0][-4:],str(g).split('.')[0]
            if s in('1435','1436','1437'):o[i]='br-199'
            elif s in('1441','1442'):o[i]='br-200'
            elif s in('1443','1444') or g in('95023','95028','95029','95030','95033','95034'):o[i]='br-202'
            else:o[i]='br-201'
    return o
# Delhi's seats by election district, as the Chief Electoral Officer lists them for 2025
DELHI={'North':[1,4,5,7,13,15,17,18],'North West':[6,8,9,10,12,14,16],'North East':[65,66,68,69,70],'Central':[2,3,19,20,21,22,23],'South':[43,45,46,47,48],'South West':[31,32,33,34,35,36,37],'East':[55,56,57,58,60,61],'West':[11,25,26,27,28,29,30],'New Delhi':[24,38,39,40,44,50],'South East':[41,42,49,51,52,53,54],'Shahdara':[59,62,63,64,67]}

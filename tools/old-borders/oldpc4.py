# oldpc4.py : corrections by hand (seats numbered in a row, equal number of seats in every Lok Sabha seat) -> out12/old/pc4.pkl
import pickle,shapefile,collections
B='./';O=pickle.load(open(B+'out12/old/pc3.pkl','rb'));N={}
for x in shapefile.Reader(B+'dl/skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.shp',encoding='latin1').iterRecords():N[x['ST_CODE'],int(x['AC_NO'])]=x['AC_NAME']
r=lambda a,b:list(range(a,b+1))
FIX={'S13':{4:r(19,24),5:r(25,30),6:r(31,35)+[48],8:r(36,41),7:[46,47]+r(49,52),9:r(42,45)+[61,62],10:r(53,58),11:[59,60]+r(63,66)},
'S22':{1:[1,2,3,5,17,18],2:[4,6,7,8,10,11],3:[9,12,13,14,19,20]},
'S10':{13:r(78,84)+[90],12:[76,77]+r(85,88)+[98,99],9:[55,56]+r(64,67)+[96,97],25:[192,193,194]+r(197,201),26:r(202,209),27:[189]+r(210,216)},
'S25':{21:r(140,146),23:[109]+r(148,153),22:r(154,160),24:r(161,166)+[169],13:r(84,88)+[90,92],14:r(93,97)+[99,107],15:[98]+r(100,103)+[105,106],18:[104,108,110,112,113,120,147],17:[111]+r(114,119),20:[91]+r(134,139),19:[89]+r(128,133),26:[167,168]+r(177,181)},
'S06':{11:[64,67,68,70,71,76,79],10:[69,72,73,74,75,77,78],16:[65,66,107,109,110,125,128],19:[126,127,129,130,131,132,137]},
'S01':{30:[201,202,204]+r(215,218),31:r(206,210)+[213,214],32:[211]+r(219,223)+[228],6:r(30,36),7:r(42,48),9:[49]+r(53,58),8:[39,40,41,50,51,52,72],5:[29,37,38,71,73,274,275]},
'S19':{10:r(80,87)+[101],12:[99,100]+r(102,108),11:r(109,117)},'S05':{1:r(1,19)+[21],2:[20]+r(22,40)},
'U05':{1:r(1,5),2:r(6,15),3:r(16,36),4:r(37,56),5:r(57,61),6:r(62,65),7:r(66,70)},
'S04':{7:[38,39,41,42,43,44],32:[188,189,190,191,193,194]},'S24':{38:[188,189,190,206,208],40:[191,192,193,204,205]},'S26':{10:r(72,78)+[80]},'S12':{26:r(178,185),27:[177]}}
for c,f in FIX.items():
    R,P=O[c];d=[a for v in f.values() for a in v];assert len(d)==len(set(d)),(c,[k for k,z in collections.Counter(d).items() if z>1])
    ch=0
    for j,v in f.items():
        for a in v:ch+=R[a]!=j;R[a]=j
    n=collections.Counter(R.values());print(c,'changed',ch,'seats per LS seat',sorted(collections.Counter(n.values()).items()),[(P[j],k) for j,k in n.items() if abs(k-len(R)/len(P))>=1][:9])
O['S24'][0][372]=75
R,P=O['S06']
for j in(9,11,16,18,20,21,22,23,24,25,26):print(j,P[j],[f"{a} {N['S06',a]}" for a in sorted(R) if R[a]==j])
R,P=O['S12']
for j in P:
    k=[a for a in sorted(R) if R[a]==j]
    if len(k)!=8:print(j,P[j],[f"{a} {N['S12',a]}" for a in k])
R,P=O['S24']
for j in P:
    k=[a for a in sorted(R) if R[a]==j]
    if len(k)!=5:print(j,P[j],[f"{a} {N['S24',a]}" for a in k])
pickle.dump(O,open(B+'out12/old/pc4.pkl','wb'))

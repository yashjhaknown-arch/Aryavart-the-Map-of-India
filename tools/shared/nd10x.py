# how far a dam lies from the place its name speaks of
import pickle,re,math,collections as C
B='./rv/'
import dams as DM
ky=lambda s:re.sub(r'(.)\1',r'\1',re.sub(r'[^a-z]','',re.sub(r'\b(dam|tank|project|reservoir|mi|m\.i\.?|irrigation|scheme|minor|medium|major|distt|storage|percolation|barrage|weir|lower|upper|no|s\.t\.?|kt|at)\b','',re.sub(r'\(.*?\)','',s).lower())))
V=pickle.load(open(B+'vp.pkl','rb'));vx=V['x'].to_numpy();vy=V['y'].to_numpy();K=C.defaultdict(list)
for i,s in enumerate(V['tv_name'].astype(str)):K[ky(s)].append(i)
def near(p):
    return any(math.hypot((vx[i]-p['x'])*.92,vy[i]-p['y'])*111<7 for i in K.get(ky(DM.name(p['dm_name'])),[]))

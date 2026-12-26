# villages and towns with 150 people and more, as points -> rv/vp.pkl
import pandas as pd,numpy as np
M=pd.read_pickle('out/w1.pkl')[['tv_name','x','y','st','t_pop2011']];M[M.t_pop2011.fillna(0)>=150].to_pickle('rv/vp.pkl');print(len(M))

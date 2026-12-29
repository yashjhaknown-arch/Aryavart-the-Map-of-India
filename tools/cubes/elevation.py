# heights of the land from the open Terrain Tiles (Mapzen/AWS: SRTM, GMTED2010, ETOPO1), zoom 7, one pixel about 1.2 km
import requests,math,os,time,concurrent.futures as cf
D='work/heights/';Z=7;n=2**Z
tx=lambda l:int((l+180)/360*n);ty=lambda a:int((1-math.asinh(math.tan(math.radians(a)))/math.pi)/2*n)
J=[(x,y) for x in range(tx(66),tx(99.5)+1) for y in range(ty(38.5),ty(5.5)+1)];S=requests.Session()
def go(j):
    f=D+f'{j[0]}_{j[1]}.png'
    if os.path.exists(f):return 1
    for i in range(4):
        try:
            r=S.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{j[0]}/{j[1]}.png',timeout=40)
            if r.status_code==200:open(f,'wb').write(r.content);return 1
        except Exception as e:pass
        time.sleep(2*(i+1))
    return 0
with cf.ThreadPoolExecutor(6) as ex:R=list(ex.map(go,J))
print(len(J),sum(R))

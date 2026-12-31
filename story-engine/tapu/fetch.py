# A: z7 elevation + Blue Marble z7 (39E-117E, 47S-52N); E: Everest z11 elevation + Sentinel-2 z11
import urllib.request,math,os,concurrent.futures as cf
def rng(Z,W,E,S,N):
    n=2**Z;tx=lambda lo:(lo+180)/360*n
    def ty(la): r=math.radians(la);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
    return int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
J=[]
a=rng(7,18,138,-50,56);print('A',a)
for x in range(a[0],a[1]+1):
    for y in range(a[2],a[3]+1):
        J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/7/{x}/{y}.png',f'A/t/e_{x}_{y}.png'))
        J.append((f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/7/{y}/{x}.jpeg',f'A/t/b_{x}_{y}.jpg'))
b=rng(11,86.15,87.75,27.2,28.75);print('E',b)
for x in range(b[0],b[1]+1):
    for y in range(b[2],b[3]+1):
        J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/{x}/{y}.png',f'E/t/e_{x}_{y}.png'));J.append((f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/11/{y}/{x}.jpg',f'E/t/s_{x}_{y}.jpg'))
def get(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    for _ in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'IndiaByBharat-reel-engine'}),timeout=40).read();open(p,'wb').write(d);return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
with cf.ThreadPoolExecutor(20) as ex: print(len(J),sum(ex.map(get,J)))

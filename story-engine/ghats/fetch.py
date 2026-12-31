# peninsula tiles: elevation z9, Sentinel-2 z9, Blue Marble z8
import urllib.request,math,os,concurrent.futures as cf
W,E,S,N=64.5,87.5,4.5,25.5
def rng(Z):
    n=2**Z;tx=lambda lo:(lo+180)/360*n
    def ty(la): r=math.radians(la);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
    return int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
J=[]
a=rng(9);print('z9',a)
for x in range(a[0],a[1]+1):
    for y in range(a[2],a[3]+1):
        J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/9/{x}/{y}.png',f'data/t/e_{x}_{y}.png'));J.append((f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/9/{y}/{x}.jpg',f'data/t/s_{x}_{y}.jpg'))
b=rng(8);print('z8',b)
for x in range(b[0],b[1]+1):
    for y in range(b[2],b[3]+1): J.append((f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/8/{y}/{x}.jpeg',f'data/t/b_{x}_{y}.jpg'))
def get(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    for _ in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'IndiaByBharat-reel-engine'}),timeout=40).read();open(p,'wb').write(d);return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
with cf.ThreadPoolExecutor(16) as ex: print(len(J),sum(ex.map(get,J)))

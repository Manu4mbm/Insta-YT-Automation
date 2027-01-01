# z7 elevation with sea floor (Terrain Tiles) + z8 Blue Marble, 46E-84E, 2N-32N ; args: outdir W E S N
import urllib.request,math,os,sys,concurrent.futures as cf
o=sys.argv[1];W,E,S,N=map(float,sys.argv[2:6]);os.makedirs(o+'/t',exist_ok=True)
def rng(Z):
    n=2**Z;tx=lambda lo:(lo+180)/360*n
    def ty(la): r=math.radians(la);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
    return int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
J=[]
for z,k in((8,'e'),(8,'b')):
    a=rng(z)
    for x in range(a[0],a[1]+1):
        for y in range(a[2],a[3]+1):
            J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png' if k=='e' else f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg',f'{o}/t/{k}_{x}_{y}.'+('png' if k=='e' else 'jpg')))
def get(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    for _ in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'IndiaByBharat-reel-engine'}),timeout=40).read();open(p,'wb').write(d);return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
with cf.ThreadPoolExecutor(20) as ex: print(len(J),sum(ex.map(get,J)))

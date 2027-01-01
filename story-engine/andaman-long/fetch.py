import urllib.request,math,os,sys,concurrent.futures as cf
# dir W E S N zoom_elev zoom_img kind(b|s)
def rng(Z,W,E,S,N):
    n=2**Z;tx=lambda lo:(lo+180)/360*n
    def ty(la): r=math.radians(la);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
    return int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
J=[]
for o,W,E,S,N,z,k in (('I',50,121,-15,44,8,'b'),('N',86.5,100,2,18,9,'s'),('V',93.35,94.35,11.85,12.75,12,'s')):
    a=rng(z,W,E,S,N);os.makedirs(o+'/t',exist_ok=True)
    for x in range(a[0],a[1]+1):
        for y in range(a[2],a[3]+1):
            J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',f'{o}/t/e_{x}_{y}.png'))
            J.append((f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg' if k=='b' else f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg',f'{o}/t/b_{x}_{y}.jpg'))
def get(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    for _ in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'IndiaByBharat-reel-engine'}),timeout=40).read();open(p,'wb').write(d);return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
with cf.ThreadPoolExecutor(20) as ex: print(len(J),sum(ex.map(get,J)))

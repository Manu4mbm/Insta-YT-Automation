import urllib.request,math,os,concurrent.futures as cf
Z=8;n=2**Z
tx=lambda lon:(lon+180)/360*n
def ty(lat): r=math.radians(lat);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
W,E,S,N=70,112,-10,26
x0,x1,y0,y1=int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
jobs=[]
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        jobs.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',f'data/t/e_{x}_{y}.png'))
        jobs.append((f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{Z}/{y}/{x}.jpeg',f'data/t/b_{x}_{y}.jpg'))
def get(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    for _ in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'IndiaByBharat-reel-engine'}),timeout=40).read();open(p,'wb').write(d);return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
print(len(jobs),x0,x1,y0,y1)
with cf.ThreadPoolExecutor(16) as ex: print(sum(ex.map(get,jobs)))

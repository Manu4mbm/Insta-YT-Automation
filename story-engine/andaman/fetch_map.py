# tiles for three maps: all India (z8), Gujarat-Mumbai (z10), Bengal-Bihar-Assam (z10)
import urllib.request,math,os,sys,json,concurrent.futures as cf
R={'bay':(8,78.2,104.8,0.6,24.6),'and':(10,91.5,94.7,10.0,14.3),'bar':(14,93.79,93.93,12.21,12.35),'pb':(13,92.62,92.86,11.56,11.78)}
def rng(z,W,E,S,N):
    n=2**z;tx=lambda lon:(lon+180)/360*n
    def ty(lat): r=math.radians(lat);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
    return int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
jobs=[];ext={}
for k,(z,*b) in R.items():
    x0,x1,y0,y1=rng(z,*b);ext[k]=(z,x0,x1,y0,y1);os.makedirs(f'data/{k}/t',exist_ok=True)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            jobs.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',f'data/{k}/t/e_{x}_{y}.png'))
            jobs.append((f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg',f'data/{k}/t/s_{x}_{y}.jpg'))
            if z==8: jobs.append((f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg',f'data/{k}/t/b_{x}_{y}.jpg'))
json.dump(ext,open('data/ext.json','w'));print(ext,len(jobs))
H='/home/claude/himalaya/data/t/'
def get(j):
    u,p=j
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    q=H+os.path.basename(p)
    if '/ind/' in p and os.path.exists(q) and os.path.getsize(q)>0: os.link(q,p);return 1
    for _ in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'IndiaByBharat-reel-engine'}),timeout=40).read();open(p,'wb').write(d);return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
with cf.ThreadPoolExecutor(12) as ex: print(sum(ex.map(get,jobs)))

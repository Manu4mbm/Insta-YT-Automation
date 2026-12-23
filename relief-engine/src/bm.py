import urllib.request,os,concurrent.futures as cf
def get(j):
    x,y=j;p=f'data/t/b_{x}_{y}.jpg'
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    u=f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/8/{y}/{x}.jpeg'
    for _ in range(4):
        try: open(p,'wb').write(urllib.request.urlopen(u,timeout=40).read());return 1
        except Exception as e: err=e
    print('fail',u,err);return 0
J=[(x,y) for x in range(169,203) for y in range(91,126)]
with cf.ThreadPoolExecutor(12) as ex: print(sum(ex.map(get,J)),len(J))

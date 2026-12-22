import math,os,subprocess,numpy as np
from PIL import Image
Z=15; O=(75.8512,26.9860)
def t(lon,lat):
    n=2**Z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y0=t(75.815,27.018);x1,y1=t(75.890,26.952)
X=range(int(x0),int(x1)+1);Y=range(int(y0),int(y1)+1)
os.makedirs('tt',exist_ok=True); A=[]
for y in Y:
    row=[]
    for x in X:
        f=f'tt/{x}_{y}.png'
        if not os.path.exists(f): subprocess.run(['curl','-sS','-m','40','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'])
        a=np.asarray(Image.open(f).convert('RGB')).astype(float); row.append(a[...,0]*256+a[...,1]+a[...,2]/256-32768)
    A.append(np.hstack(row))
A=np.vstack(A); print(A.shape,A.min(),A.max())
# resample to local metres grid 5 m
n=2**Z*256
gx=np.arange(-3200,3201,5.);gy=np.arange(-3200,3201,5.)
lon=O[0]+gx/(111320*math.cos(math.radians(O[1])));lat=O[1]+gy/110850
px=(lon+180)/360*n-X[0]*256-.5; py=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n-Y[0]*256-.5
from scipy.ndimage import map_coordinates
PY,PX=np.meshgrid(py,px,indexing='ij'); H=map_coordinates(A,[PY,PX],order=3,mode='nearest').astype(np.float32); np.save('H5.npy',H)
f=lambda x,y:H[int((y+3200)/5),int((x+3200)/5)]
for n_,p in dict(lake=(150,-20),kesar=(130,-130),jaleb=(-10,100),diwan=(-30,25),aram=(-85,-10),man=(-112,-65),south=(-170,-110),jaigarh=(-650,-300),slope1=(20,-20),slope2=(60,-60),ramp=(90,100),town=(300,300),east=(320,-100)).items(): print(n_,p,round(float(f(*p)),1))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(20,10));ax[0].imshow(H,origin='lower',extent=[-3200,3200,-3200,3200],cmap='terrain')
s=slice(440,841);c=ax[1].contour(np.arange(-1000,1001,5),np.arange(-1000,1001,5),H[s,s],levels=range(360,620,10),cmap='viridis');ax[1].clabel(c,fontsize=7);ax[1].set_aspect('equal');fig.tight_layout();fig.savefig('terr.png',dpi=55)

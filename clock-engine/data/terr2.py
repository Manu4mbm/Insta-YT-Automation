import urllib.request,math,numpy as np,io
from PIL import Image
z=13;n=2**z
def tx(lon): return (lon+180)/360*n
def ty(lat): r=math.radians(lat);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
W,S,E,N=75.77,26.87,75.90,27.02
x0,x1=int(tx(W)),int(tx(E));y0,y1=int(ty(N)),int(ty(S))
H=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=60).read();a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32);H[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
np.save('H13.npy',H);np.save('H13meta.npy',np.array([x0,y0,n]));print(H.shape,H.min(),H.max(),(x1-x0+1)*(y1-y0+1),'tiles')

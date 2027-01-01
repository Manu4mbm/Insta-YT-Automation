import pyproj,json,numpy as np
GD={}
for n in 'INV':
    g=json.load(open(f'{n}/geo.json'));GD[n]=(pyproj.Proj(proj='laea',lat_0=g['lat'],lon_0=g['lon'],ellps='WGS84'),g['R']*1e5,np.memmap(f'{n}/hB.f32',np.float32,'r',shape=(4100,3500)),g['R'])
def pa(n,lo,la): P,U,_,_=GD[n];return tuple(v/U for v in P(lo,la))
def hat(n,lo,la,r=0):
    x,y=pa(n,lo,la);i=int(y*100+2050);j=int(x*100+1750)
    if not(r<=i<4100-r and r<=j<3500-r): return 0.
    return float(GD[n][2][i-r:i+r+1,j-r:j+r+1].max())

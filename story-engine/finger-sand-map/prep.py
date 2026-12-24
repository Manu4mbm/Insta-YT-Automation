# static fields for the sand map, canvas 1620x2880 (1.5 x the video), 0.5 px per km
import numpy as np,cv2,json,pyproj
CW,CH,S=1620,2880,.505;R=1.5
P=pyproj.Proj(proj='lcc',lat_1=14,lat_2=34,lat_0=24,lon_0=82,ellps='WGS84')
def ll(lo,la): X,Y=P(lo,la);return CW/2+(np.asarray(X)/1000-28)*S,1540-(np.asarray(Y)/1000+140)*S
D='/home/claude/himalaya/data/';HW,HH=3500,4100
yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32);km=(xx-CW/2)/S+28;kn=-(yy-1540)/S-140;u=km+1750-.5;v=kn+2050-.5
def rm(n,dt,ch=1,inter=cv2.INTER_LINEAR,blur=0,bv=0):
    a=np.fromfile(D+n,dt).reshape(HH,HW);a=a.astype(np.float32);a=cv2.GaussianBlur(a,(0,0),blur) if blur else a;return cv2.remap(a,u,v,inter,borderMode=cv2.BORDER_CONSTANT,borderValue=bv)
h=rm('h.f32',np.float32,blur=1.0);rd=rm('rd.u8',np.uint8,bv=255);rid=rm('rid.u8',np.uint8,inter=cv2.INTER_NEAREST);ral=rm('ral.u16',np.uint16,inter=cv2.INTER_NEAREST)
print('h',h.min(),h.max(),'rd',rd.min(),rd.max(),'rid',np.unique(rid)[:12],'ral',ral.max())
g=json.load(open('/home/claude/ne/ne_10m_admin_0_countries_ind.geojson'));land=np.zeros((CH,CW),np.uint8);ind=np.zeros((CH,CW),np.uint8)
def ring(q): q=np.array(q)[:,:2];return np.stack(ll(q[:,0].clip(45,120),q[:,1].clip(-15,55)),1)
for f in g['features']:
    ge=f['geometry'];ps=ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']];I=f['properties'].get('ADM0_A3')=='IND'
    for p in ps:
        q=np.array(p[0])
        if q[:,0].max()<50 or q[:,0].min()>112 or q[:,1].max()<-8 or q[:,1].min()>48: continue
        c=ring(p[0]);k=np.int32(c*16);cv2.fillPoly(land,[k],255,cv2.LINE_AA,4)
        if I: cv2.fillPoly(ind,[k],255,cv2.LINE_AA,4)
    if I: main=max(ps,key=lambda p:len(p[0]));big=sorted(ps,key=lambda p:-abs(cv2.contourArea(np.float32(ring(p[0])))))
def grow(p,r):   # small islands would vanish in the sand: draw them a little larger
    for q in p: cv2.circle(land,(int(q[0]),int(q[1])),r,255,-1,cv2.LINE_AA);cv2.circle(ind,(int(q[0]),int(q[1])),r,255,-1,cv2.LINE_AA)
def sdf(m): return (cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((m<=127).astype(np.uint8),cv2.DIST_L2,5)).astype(np.float32)
# the finger's path
c=ring(main[0]);print('ring',len(c))
s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];n=int(s[-1]);t=np.arange(n);c=np.stack([np.interp(t,s,c[:,i]) for i in(0,1)],1)
def sm(c,sg): k=int(sg*4);w=np.exp(-.5*(np.arange(-k,k+1)/sg)**2);w/=w.sum();return np.stack([np.convolve(np.r_[c[-k:,i],c[:,i],c[:k,i]],w,'valid') for i in(0,1)],1)
c=sm(c,3.2);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[c,c[:1]],axis=0).T))];n=int(s[-1]);t=np.arange(n);cc=np.r_[c,c[:1]];c=np.stack([np.interp(t,s,cc[:,i]) for i in(0,1)],1)
area=np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1]);c=c if area>0 else c[::-1]   # clockwise on screen
st=np.array(ll(68.6,23.3));i=np.argmin(np.hypot(*(c-st).T));c=np.roll(c,-i,0);print('path',len(c),'px',c.min(0),c.max(0))
isl=[]
for P0,P1 in [((92.95,13.55),(92.55,10.75))]: a=np.array(ll(*P0));b=np.array(ll(*P1));k=np.linspace(0,1,int(np.hypot(*(b-a))))[:,None];isl.append(a+(b-a)*k+np.c_[6*np.sin(k*5)*0,0*k])
dots=[(92.78,9.17),(93.5,8.0),(93.82,7.02),(72.2,11.3),(72.75,10.6),(73.05,8.3)]
for d in dots: a=np.array(ll(*d));isl.append(np.stack([a+[0,-2.5+q] for q in range(6)]))
grow(isl[0][::3],4);[grow(x[2:3],6 if i<3 else 5) for i,x in enumerate(isl[1:])]
segs=[c]+isl;A=np.zeros((CH,CW),np.float32);z=np.full((CH,CW),255,np.uint8);o=0;info=[]
for q in segs:
    info.append([o,o+len(q)])
    for j,(x,y) in enumerate(q): z[int(y+.5),int(x+.5)]=0;A[int(y+.5),int(x+.5)]=max(A[int(y+.5),int(x+.5)],0) or o+j
    o+=len(q)+400
d,l=cv2.distanceTransformWithLabels(z,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lut=np.zeros(l.max()+1,np.float32);lut[l[z==0]]=A[z==0];sa=lut[l];d=cv2.GaussianBlur(d,(0,0),.8);sa=cv2.medianBlur(sa,5)
rv=((rd<5)*255).astype(np.uint8);rv[0]=0;d2,l2=cv2.distanceTransformWithLabels(255-rv,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lu=np.zeros(l2.max()+1,np.float32);mm=rv>0;lu[l2[mm]]=ral.astype(np.float32)[mm];ral=cv2.medianBlur(lu[l2],5);rd=cv2.GaussianBlur(d2,(0,0),1.0);print('river px',mm.sum(),'dist',rd.max())
rel=np.clip(h,0,8.5)*np.clip(cv2.GaussianBlur(ind,(0,0),2)/255.,0,1);sl=sdf(land);si=sdf(ind)
cd=cv2.GaussianBlur(np.maximum(-sl,0),(0,0),2)
np.savez('data/path.npz',P=np.vstack(segs),info=np.array(info))
np.stack([d,sa,rel.astype(np.float32),cv2.GaussianBlur(sl,(0,0),.8),cv2.GaussianBlur(si,(0,0),.8),rd,ral.astype(np.float32),rid.astype(np.float32)],-1).astype(np.float32).tofile('data/F.f32')
rng=np.random.default_rng(4);N=1024
def til(c,sd): r=np.random.default_rng(sd).random((c,c)).astype(np.float32);k=N//c;p=np.pad(r,2,mode='wrap');return cv2.resize(p,((c+4)*k,(c+4)*k),interpolation=cv2.INTER_CUBIC)[2*k:2*k+N,2*k:2*k+N]
nz=lambda a:(a-a.min())/(a.max()-a.min());g0=rng.random((N,N)).astype(np.float32);g1=cv2.GaussianBlur(np.pad(rng.random((N,N)).astype(np.float32),8,mode='wrap'),(0,0),1.1)[8:-8,8:-8]
np.dstack([g0,nz(g1),nz(til(16,1)*.5+til(32,2)*.3+til(64,3)*.2),nz(til(4,5)*.5+til(8,6)*.35+til(16,7)*.2+til(64,8)*.06)]).astype(np.float32).tofile('data/N.f32')
v=np.dstack([ind,land,np.clip(255-rd*8,0,255).astype(np.uint8)]);[cv2.circle(v,(int(x),int(y)),2,(0,0,255),-1) for x,y in c[::4]];cv2.imwrite('out/f.jpg',cv2.resize(v,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
for n_,q in dict(him=(79,31.6),ghat=(74.6,14.5),arav=(73.6,25.4),ganga=(82.5,25.6),brah=(93.2,26.6),narm=(76.6,22.3),goda=(79.8,18.7),arab=(66.5,17.5),bay=(88.5,14.5),ocean=(78.5,5.0),kanya=(77.55,8.08)).items(): print(n_,[round(float(a)/1.5) for a in ll(*q)],end=' ')
print(info)

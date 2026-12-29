# painted layers for the all-India map: red.u8 (when Company power arrived), realm.u8 + rz.u8 (states about 1760), gold.u8, line.json (1947)
import numpy as np,cv2,json,sys;sys.path.insert(0,'src')
from dem import ext,pxf,G
from scipy.spatial import cKDTree
z,x0,x1,y0,y1=ext['ind'];W,H=(x1-x0+1)*256,(y1-y0+1)*256;px=pxf('ind');K=4;w,h=W//K,H//K
def mask(codes,fn=None):
    m=np.zeros((H,W),np.uint8)
    for f in G['features']:
        if f['properties'].get('ADM0_A3') not in codes: continue
        ge=f['geometry']
        for p in(ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]):
            q=np.array(p[0])[:,:2]
            if q[:,1].max()<4 or q[:,0].min()>100 or q[:,0].min()>92.0 and q[:,1].max()<15: continue
            X,Y=px(q[:,0].clip(40,130),q[:,1].clip(-25,60));cv2.fillPoly(m,[np.int32(np.stack([X,Y],1)*16)],255,cv2.LINE_AA,4)
    return m
land=mask(('IND','PAK','BGD'));ls=cv2.resize(land,(w,h),interpolation=cv2.INTER_AREA)
r=np.random.default_rng(4)
def noise(a,b,s): return sum(cv2.resize(r.standard_normal((n,n)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*q for n,q in((a,1.),(b,.5)))*s
yy,xx=np.mgrid[0:h,0:w].astype(np.float32);wx,wy=xx*K+noise(26,60,16),yy*K+noise(26,60,16);Q=np.stack([wx,wy],-1).reshape(-1,2)
def up(a,inside,nev=255):
    """big soft-edged version, `nev` outside the land"""
    A=cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR);return np.where(inside>127,A.clip(0,250),nev).astype(np.uint8)
# ---- red
S=[(80.27,13.08,1639),(72.85,19.0,1668),(88.36,22.57,1690),(88.5,24.,1757),(90.5,24,1758),(90.8,22.6,1760),(85.3,25.4,1765),(87,25.8,1765),(83.4,18.2,1766),(81.7,16.8,1766),(79.8,12.8,1763),(83,25.3,1775),(75.9,11.2,1792),(78,11.2,1792),(77,11,1799),(74.9,13.2,1799),(76.4,12.7,1799),(76.8,14,1799),(79.5,11.9,1801),(78.6,10.3,1801),(78,9.2,1801),(79.8,14.5,1801),(77.9,15,1800),(78.5,17.8,1798),(77.3,18.9,1800),(76.6,16.4,1800),(79.6,18.8,1800),(79.5,27.4,1801),(78.9,28.7,1801),(77.2,28.6,1803),(78,27,1803),(80,25.3,1804),(85.8,20.4,1803),(84,19.6,1804),(79.3,30,1815),(77.3,31.4,1815),(73.3,26.2,1818),(75.8,26.8,1818),(74,24.7,1818),(71,27,1818),(73.6,28.4,1818),(72.6,23,1817),(70.8,22.2,1807),(69.6,23.4,1819),(74.4,18,1818),(75,20.4,1818),(76,22.6,1818),(78,23.6,1818),(80.2,23.2,1818),(75.6,15.6,1818),(92.4,26.3,1826),(95,27.4,1838),(91.8,25.4,1835),(93.9,24.7,1834),(91.6,23.6,1809),(68.4,25.3,1843),(68.4,27.6,1843),(71.4,30,1849),(74.2,31.5,1849),(71.4,33.6,1849),(73,33.3,1849),(75.9,31.2,1846),(74.6,34.2,1846),(77.6,34.2,1846),(76.6,32.6,1846),(79.1,21.1,1853),(82,21.4,1853),(81.6,19.3,1853),(77.4,20.6,1853),(74.2,17.3,1848),(81,26.9,1856),(82.6,27,1856),(85,23.4,1820),(76.9,8.9,1795),(76.4,10.1,1791),(83.2,23.6,1818),(94,28.2,1880),(96,28,1880),(92.8,23.2,1885),(94.4,26,1880),(66.3,28.3,1900),(64,27,1900),(66.8,30.4,1900),(88.5,27.4,1861),(74,36,1870),(79,35.5,1860)]
P=np.array([px(a,b) for a,b,_ in S]);Y=np.array([c for *_,c in S],float);d,i=cKDTree(P).query(Q,k=1);yr=Y[i].reshape(h,w)+np.clip(d.reshape(h,w)/14,0,16);yr=cv2.GaussianBlur(yr.astype(np.float32),(0,0),1.6)
u=np.interp(yr,[1639,1690,1757,1800,1857,1900],[0,30,60,130,238,249]);up(u,land).tofile('data/ind/red.u8')
# ---- states about 1760
C=dict(oth=(150,150,150),mar=(40,130,245),niz=(70,170,60),mys=(150,60,200),sik=(230,190,40),awa=(120,70,235),ben=(215,120,50),raj=(60,205,240),car=(170,200,90),tra=(190,170,40))
R=[('mar',a,b) for a,b in((74,18.6),(75,20.9),(77.4,20.6),(76,23),(78.4,22.5),(80,21.3),(84.6,20.9),(78.8,25),(72.6,22.6),(82,21.8),(75,16.7),(71,22),(80.5,23.3))]+[('niz',a,b) for a,b in((78.5,17.4),(76.9,18.6),(79.6,18.6),(77.4,16.3),(81,17.2),(78.7,15.6),(82.6,18.3))]+[('mys',a,b) for a,b in((76.6,12.6),(75.6,14),(77.3,13.6),(75.4,12.4),(77.3,11.6))]+[('car',a,b) for a,b in((79.4,12.3),(78.7,10.4),(79.8,14.),(78,9.1))]+[('tra',a,b) for a,b in((76.9,8.9),(76.4,10))]+[('ben',a,b) for a,b in((88,24),(85.2,25.2),(90.4,24),(86.4,23),(90.4,22.6),(87.4,26))]+[('awa',a,b) for a,b in((81,26.8),(82.6,26.2),(80.2,27.4),(81.8,25.4),(83.3,26.8))]+[('raj',a,b) for a,b in((73.4,26),(75.4,26.6),(74,24.8),(71,26.9),(73.6,28.1),(76.4,25.6))]+[('sik',a,b) for a,b in((74.9,31.5),(74,31),(76.1,30.6),(73.6,32.3),(75.8,31.9))]+[('oth',a,b) for a,b in((79.1,28.9),(77.2,28.5),(77.6,27.3),(72,30.4),(71,33.4),(74.4,34.3),(77.4,34.2),(68.4,26),(66,28),(93,26.5),(95.2,27.6),(93.6,24.6),(91.6,25.3),(92.6,23.2),(91.4,23.7),(77.2,32),(79.4,30.6),(74,36),(83.6,23.4),(82,19),(69.6,23.4),(85,22.2),(94.6,28.4),(88.5,27.4))]
P=np.array([px(a,b) for _,a,b in R]);names=list(C);I=np.array([names.index(a) for a,*_ in R]);d,i=cKDTree(P).query(Q,k=1);rid=I[i].reshape(h,w).astype(np.uint8);d=d.reshape(h,w)
rid=cv2.medianBlur(rid,7);order=dict(oth=0,ben=0,raj=0,car=0,tra=0,mar=1,niz=2,mys=3,sik=4,awa=5);o=np.array([order[n] for n in names]);D=np.zeros((h,w),np.float32)
for k in range(len(names)): m=rid==k;D[m]=np.clip(d[m]/max(1,np.percentile(d[m],99)),0,1)
up(o[rid]*41+D*36,land).tofile('data/ind/rz.u8')
col=np.array([C[n] for n in names],np.uint8)[rid];RID=cv2.resize(rid,(W,H),interpolation=cv2.INTER_NEAREST);RID=cv2.medianBlur(RID,9);A=np.zeros((H,W,4),np.uint8);A[...,:3]=np.array([C[n] for n in names],np.uint8)[RID]
al=np.where(RID==0,.42,.80);e=np.zeros((H,W),np.uint8)
for k in range(len(names)): m=(RID==k).astype(np.uint8);e|=cv2.morphologyEx(m,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
e=(cv2.GaussianBlur((e*255*(land>200)).astype(np.uint8),(0,0),1.3).astype(np.float32)/255*1.5).clip(0,1);A[...,:3]=(A[...,:3]*(1-e[...,None])+np.array((225,250,255))*e[...,None]).astype(np.uint8);A[...,3]=(np.maximum(al,e)*255*(land/255.)).astype(np.uint8);A.tofile('data/ind/realm.u8')
# ---- gold: covers a share of India equal to the clock value
ind=mask(('IND',));si=cv2.resize(ind,(w,h),interpolation=cv2.INTER_AREA);c=px(77.5,24.2);q=np.hypot((xx*K-c[0])/1.0,(yy*K-c[1])/1.25)+noise(12,30,95);v=np.full((h,w),255.,np.float32);m=si>20;k=q[m].argsort().argsort();v[m]=k/len(k)*250;v2=cv2.inpaint(v.clip(0,255).astype(np.uint8),(~m).astype(np.uint8)*255,5,cv2.INPAINT_TELEA) if False else v
v2=v.copy();dl=cv2.dilate(np.where(m,v,0),np.ones((5,5)));v2[~m]=dl[~m];up(v2,ind).tofile('data/ind/gold.u8')
# ---- the 1947 line
def rings(c): return [np.array(p[0])[:,:2] for f in G['features'] if f['properties'].get('ADM0_A3')==c for p in(f['geometry']['coordinates'] if f['geometry']['type']=='MultiPolygon' else [f['geometry']['coordinates']])]
out={}
for c,ok in(('PAK',lambda q:(q[:,1]<32.75)&(q[:,1]>23.6)),('BGD',lambda q:q[:,1]>0)):
    t=cKDTree(np.concatenate(rings(c)));L=[]
    for q in rings('IND'):
        if len(q)<300: continue
        n=t.query(q)[0]<.012;n&=ok(q);s=[]
        for j in range(len(q)):
            if n[j]: s.append(q[j].tolist())
            else:
                if len(s)>12: L.append(s[::3]+[s[-1]])
                s=[]
        if len(s)>12: L.append(s[::3]+[s[-1]])
    out[c]=L;print(c,[len(s) for s in L][:12])
json.dump(out,open('data/line.json','w'))

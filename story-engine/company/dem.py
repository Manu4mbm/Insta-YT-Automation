import numpy as np,cv2,json,sys,subprocess
ext=json.load(open('data/ext.json'));G=json.load(open('/home/claude/ne/ne_10m_admin_0_countries_ind.geojson'))
def pxf(k):
    z,x0,x1,y0,y1=ext[k];n=2**z
    def f(lo,la): la=np.radians(np.asarray(la,float));return ((np.asarray(lo,float)+180)/360*n-x0)*256,((1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2*n-y0)*256
    return f
if __name__=='__main__':
    for k in sys.argv[1:]:
        z,x0,x1,y0,y1=ext[k];W,H=(x1-x0+1)*256,(y1-y0+1)*256;h=np.zeros((H,W),np.float32)
        for x in range(x0,x1+1):
            for y in range(y0,y1+1): a=cv2.imread(f'data/{k}/t/e_{x}_{y}.png').astype(np.float32);h[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,2]*256+a[...,1]+a[...,0]/256-32768
        px=pxf(k);land=np.zeros((H,W),np.uint8);ind=land.copy()
        for f in G['features']:
            ge=f['geometry'];I=f['properties'].get('ADM0_A3')=='IND'
            for p in(ge['coordinates'] if ge['type']=='MultiPolygon' else [ge['coordinates']]):
                q=np.array(p[0])[:,:2]
                if q[:,0].max()<60 or q[:,0].min()>106 or q[:,1].max()<0 or q[:,1].min()>42: continue
                X,Y=px(q[:,0].clip(40,130),q[:,1].clip(-25,60));P=np.int32(np.stack([X,Y],1)*16);cv2.fillPoly(land,[P],255,cv2.LINE_AA,4);(cv2.fillPoly(ind,[P],255,cv2.LINE_AA,4) if I else None)
        h.tofile(f'data/{k}/h.f32');land.tofile(f'data/{k}/land.u8');ind.tofile(f'data/{k}/ind.u8');hs=np.where(land>127,np.maximum(h,.2),h);hs.astype(np.float32).tofile('/tmp/hs.f32');(land<=127).astype(np.uint8).tofile('/tmp/sea.u8')
        subprocess.run(['src/pflood','/tmp/hs.f32','/tmp/sea.u8',f'data/{k}/E.f32',str(W),str(H)],check=True);E=np.fromfile(f'data/{k}/E.f32',np.float32).reshape(H,W);print(k,W,H,'flooded at 66 m, share of land:',round(float(((E<66)&(land>127)).sum()/(land>127).sum()),3),'of India:',round(float(((E<66)&(ind>127)).sum()/(ind>127).sum()),3))

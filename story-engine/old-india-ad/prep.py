import onnxruntime as ort,cv2,numpy as np,time,sys,os
o=ort.SessionOptions();o.intra_op_num_threads=2
P=['CPUExecutionProvider']
up=ort.InferenceSession('models/up_span.onnx',o,providers=P);da=ort.InferenceSession('models/da.onnx',o,providers=P);seg=ort.InferenceSession('models/isnet.onnx',o,providers=P)
for s in(up,da,seg): print([(i.name,i.shape,i.type) for i in s.get_inputs()],[(i.name,i.shape) for i in s.get_outputs()][:1])
for n in sys.argv[1:]:
    t=time.time();im=cv2.imread(f'img/{n}.png');H,W=im.shape[:2];x=im[:,:,::-1].astype(np.float32)/255
    if not os.path.exists(f'hi/{n}.png'):
        ts=256;pad=16;out=np.zeros((H*4,W*4,3),np.uint8);xp=np.pad(x,((pad,pad+ts),(pad,pad+ts),(0,0)),'reflect')
        for y0 in range(0,H,ts):
            for x0 in range(0,W,ts):
                c=xp[y0:y0+ts+2*pad,x0:x0+ts+2*pad].transpose(2,0,1)[None]
                r=up.run(None,{up.get_inputs()[0].name:c.astype(np.float32)})[0][0].transpose(1,2,0)[pad*4:(pad+ts)*4,pad*4:(pad+ts)*4]
                h=min(ts,H-y0)*4;w=min(ts,W-x0)*4;out[y0*4:y0*4+h,x0*4:x0*4+w]=(np.clip(r[:h,:w],0,1)*255+.5).astype(np.uint8)
        cv2.imwrite(f'hi/{n}.png',cv2.resize(out[:,:,::-1],(W*2,H*2),interpolation=cv2.INTER_AREA))
    a=time.time()
    m=np.array([.485,.456,.406],np.float32);sd=np.array([.229,.224,.225],np.float32)
    d=cv2.resize(x,(518,924),interpolation=cv2.INTER_CUBIC);d=((d-m)/sd).transpose(2,0,1)[None].astype(np.float32)
    try: r=da.run(None,{da.get_inputs()[0].name:d})[0].squeeze()
    except Exception as e:
        print(str(e)[:120]);d=cv2.resize(x,(518,518));r=da.run(None,{da.get_inputs()[0].name:((d-m)/sd).transpose(2,0,1)[None].astype(np.float32)})[0].squeeze()
    r=(r-r.min())/(r.max()-r.min());cv2.imwrite(f'dep/{n}.png',(cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)*65535).astype(np.uint16))
    s=cv2.resize(x,(1024,1024),interpolation=cv2.INTER_LINEAR)-.5
    q=seg.run(None,{seg.get_inputs()[0].name:s.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();q=(q-q.min())/(q.max()-q.min())
    cv2.imwrite(f'msk/{n}.png',(cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR)*255).astype(np.uint8))
    print(n,'up',round(a-t,1),'rest',round(time.time()-a,1),r.shape,flush=True)

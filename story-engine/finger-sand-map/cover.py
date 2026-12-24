import sys;sys.path.insert(0,'src')
from scenes import *
c,z=np.array([810.,1420.]),1.0;a=np.array([c[0],c[1],z,26.4,12000,1,1,1,1,0,0,0],np.float32);im=np.empty((H,W,3),np.uint8);L.frame(a.ctypes.data_as(ctypes.c_void_p),W,H,im.ctypes.data_as(ctypes.c_void_p))
im=np.ascontiguousarray(hand(im,628,1090,1.0,0.,1.));shade(im,150,640,.36);put(im,spr('h1'),540,262);put(im,spr('h2'),540,436);cv2.imwrite('out/ungli-cover.jpg',im,[1,93]);cv2.imwrite('/tmp/cv.jpg',cv2.resize(im,(540,960),interpolation=3))

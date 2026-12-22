import numpy as np;from mesh import sd as S
r=np.random.default_rng(12)
pal=[((3,.62,.14),(1.3,.18,.05)),((.45,1.5,3),(.2,.5,1.6)),((3,.32,.75),(1.4,.1,.5)),((.6,2.8,.8),(.25,1.2,.25)),((3,2.1,.7),(1.9,.9,.15)),((1.9,.7,3),(.8,.2,1.6))]
L=[]
def b(t,s,z,c,R,n,k,d=None): p=S(s,r.uniform(-120,-60) if d is None else d);L.append([t,p[0],p[1],z,*pal[c][0],*pal[c][1],R,n,k])
xs=[10,70,-25,95,35,-50,60,5,110,30,-15,85]
b(.10,-20,170,4,34,230,0);b(.55,60,185,2,34,230,1)
for i in range(12):
    t=1.0+i*.625;down=i%4==0
    b(t,xs[i]+r.uniform(-8,8),r.uniform(150,205),i%6,38 if down else r.uniform(25,33),260 if down else 200,[0,1,0,2][i%4])
    if down: b(t+.02,xs[i]+(70 if xs[i]<40 else -75),r.uniform(140,175),(i+3)%6,28,190,0)
    if i%2: b(t+.31,r.uniform(-45,115),r.uniform(130,165),(i+2)%6,20,140,1)
for j,(s,z,c,R,k) in enumerate(((42,205,4,46,2),(-25,175,0,36,0),(108,178,2,36,0),(8,150,3,28,1),(78,148,1,28,1))): b(8.5+.03*j,s,z,c,R,300 if j==0 else 230,k)
b(8.95,-45,195,5,26,170,1);b(9.1,125,200,3,26,170,1)
L.sort();open('../bin/fw.txt','w').write('\n'.join(' '.join(f'{x:.3f}' if j<11 else str(int(x)) for j,x in enumerate(l)) for l in L));print(len(L))

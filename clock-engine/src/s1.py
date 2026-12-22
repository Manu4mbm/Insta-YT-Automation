from kit import *; from hawa import hawa; from city import *
def disc_sun(sc,tc,static=False):
    """mandala floor for the first scene: sun of Jaipur in blue-pottery enamel, brass and gold; opens at tc"""
    o=lambda *a:None if static else list(a)
    # fixed outer rim
    m=M();ring(m,27.2,30.5,-.6,.55,WOOD,160);ring(m,30.5,31.1,-.6,.75,BRASS,160);ring(m,26.8,27.2,-.6,.75,BRASS,160);radbox(m,28.2,120,.9,.10,.50,.60,BRASS);radbox(m,28.5,24,1.7,.26,.50,.68,GOLD);balls(m,29.8,60,.17,.62,GOLD);sc.put(m)
    # gear pit
    m=M();ring(m,0,27,-2.6,-2.2,IRON,96);ring(m,17.7,18.1,-2.4,.35,BRASS,128);sc.put(m)
    g1=M();gear(g1,3.0,26,.45,BRASS);g2=M();gear(g2,2.0,18,.5,COPPER,spokes=5);g3=M();gear(g3,1.25,13,.5,GOLD,spokes=4);G=[sc.proto(g1,'g1'),sc.proto(g2,'g2'),sc.proto(g3,'g3')]
    r=np.random.default_rng(4);n=16
    for i in range(n):
        a=i*2*np.pi/n;sg=1 if i%2 else -1;k=i%2
        sc.put(G[k],T(22.4*math.cos(a),22.4*math.sin(a),-1.3+.25*k),o(Spin(sg*(1.0 if k==0 else 1.5))))
        a+=np.pi/n;sc.put(G[2],T(19.6*math.cos(a),19.6*math.sin(a),-.9),o(Spin(-sg*2.2)))
    # rotating toothed ring over the pit
    m=M();ring(m,24.4,26.6,-.5,.42,COBALT,160);ring(m,24.0,24.4,-.6,.55,BRASS,160);studs(m,25.5,48,.78,.34,.30,.42,GOLD);studs(m,25.5,48,.30,.18,.18,.42,TURQ,np.pi/48);a=np.arange(110)*2*np.pi/110;ax=np.stack([np.cos(a),np.sin(a)],1);boxes(m,ax*23.75,ax,.35,.30,-.45,.35,BRASS);sc.put(m,None,o(Spin(-.30)))
    # inner platform
    m=M();ring(m,0,17.7,-2.4,.0,STONE,128);ring(m,16.9,17.7,0,.30,BRASS,128);ring(m,14.6,16.9,0,.16,COBALT,128);studs(m,15.75,40,.7,.30,.26,.16,GOLD);ring(m,14.2,14.6,0,.26,BRASS,128);inlay(m,14.0,20);sc.put(m,None,o(Spin(0,fn=lambda t:.55*(1-smooth((t-tc)/1.2)))))
    # sun: rays slide outward and sink, revealing the slot
    ray=M();petal(ray,7.6,2.35,.75,COBALT,GOLD,.11,z=.10);ray2=M();petal(ray2,6.2,1.5,.95,GOLD,z=.28);ray3=M();petal(ray3,4.4,1.7,.70,TURQ,GOLD,.12,z=.42);rp=[sc.proto(ray,'ray1'),sc.proto(ray2,'ray2'),sc.proto(ray3,'ray3')]
    n=16
    spin=Spin(0,fn=lambda t:.9*t if False else 1.1*(inout(t/(tc+.6)))-1.1)
    for i in range(n):
        a=i*2*np.pi/n
        for k,(r0,da) in enumerate(((6.4,0),(5.2,np.pi/n),(2.2,0))):
            tt=tc+.02*i+.10*(2-k)
            A=Rz(a+da);sl=lambda t,tt=tt:bT(len(t),np.array([9.,0,0])[None]*inout((t-tt)/.75)[:,None])@bT(len(t),np.array([0,0,-3.2])[None]*smooth((t-tt-.25)/.55)[:,None])@bR((0,1,0),.9*smooth((t-tt)/.5))
            ops=[spin,(lambda t,A=A:np.tile(A@T(r0_[k],0,0),(len(t),1,1))) ] if False else None
            def f(t,A=A@T(r0,0,0),tt=tt):
                return spin(t)@np.tile(A,(len(t),1,1))@bT(len(t),np.array([7.5,0,0])[None]*inout((t-tt)/.8)[:,None])@bR((0,1,0),-.0-1.15*smooth((t-tt)/.5))@bT(len(t),np.array([-14.,0,0])[None]*smooth((t-tt-.12)/.7)[:,None])
            sc.put(rp[k],None,o(f) if not static else None)
    m=M();ring(m,0,2.6,0,.55,BRASS,64);a=np.linspace(0,np.pi/2,9);revolve(m,(0,0),[(2.25*math.cos(t)+1e-3,.5+1.5*math.sin(t)) for t in a],GOLD,48);radbox(m,2.42,24,.22,.10,.5,.72,RED);sc.put(m,None,o(Rise(tc-.1,.6,(0,0,0)),lambda t:bT(len(t),np.array([0,0,-5.])[None]*inout((t-tc)/.6)[:,None])))
    m=M();ring(m,6.0,13.9,0.,.07,WOOD,96);radbox(m,13.3,72,.55,.08,.05,.13,GOLD);sc.put(m,None,o(lambda t:bT(len(t),np.array([0,0,-.4])[None]*smooth((t-tc-.4)/.4)[:,None])))
def build(name,F,fps=30.):
    sc=Scene(name,F,fps);t=sc.t;tc=2.0
    disc_sun(sc,tc);on=lambda t:.12+1.0*smooth((t-4.6)/1.6)
    hawa(sc,tc+.25,T(0,3.0,0),1.0,on)
    st=lambda x,y:not(abs(y+0)<3.2 or abs(x)<3.2)
    c=city(sc,34,250,3.7,keep=st,wave=(1.6,38,110),ground=31.05)
    for s in((1,0),(-1,0),(0,1),(0,-1)):
        s=np.array(s,float);q,L=road(np.stack([s*31.1+(s*260)*k for k in np.linspace(0,1,40)]),.9,z=.0);sc.put(q);lamps_line(sc,s*33,s*250,4.2,1.5,off=2.3,ton=2.2,v=60,k=16)
    hills(sc);lamps_scatter(sc,1500,40,250,(1.5,7),k=7)
    for x in(-13,-5,5,13): sc.light((x,-9,1.2),(60,34,16),26,lambda t:smooth((t-3.4)/1.2))
    sc.light((0,-20,16),(40,22,9),44,lambda t:1-.9*smooth((t-2)/2))
    return sc
if __name__=='__main__':
    F=300;sc=build('s1',F);t=sc.t
    k=[0,1.3,2.4,3.6,5.2,7.2,10.0]
    az=keys(k,[-2.6,-2.3,-2.1,-1.95,-1.86,-1.76,-1.66],t,'c');el=keys(k,[1.50,1.42,1.18,.66,.30,.17,.13],t,'c');R=keys(k,[30,36,52,74,86,86,80],t,'c');tz=keys(k,[0,0,3,9,12.5,14,15],t,'c')
    o=np.stack([R*np.cos(el)*np.cos(az),R*np.cos(el)*np.sin(az),tz+R*np.sin(el)],1);tg=np.stack([0*t,0*t+1.5,tz],1);o[:,1]+=0
    zf=np.linalg.norm(o-np.stack([0*t,-1+0*t,tz],1),axis=1)
    cam=track(F,ox=o[:,0],oy=o[:,1],oz=o[:,2],tx=tg[:,0],ty=tg[:,1],tz=tg[:,2],fov=46,zf=zf,ap=.007,kc=(2.5,1.85,1.25),lit=1.)
    sc.write(cam)

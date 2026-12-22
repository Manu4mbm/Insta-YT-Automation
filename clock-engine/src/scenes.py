import sys; from lib import *
A_=lambda tk,vk:(lambda t:keys(tk,vk,t,'c'))
HID=lambda t0:(lambda t:bS(len(t),np.where(t<t0,0.,1.)))
NIGHT=dict(ap=.007,kc=(2.5,1.85,1.25))
# =================================================== S1 Hawa Mahal (0 - 8.75 s)
def s1():
    import s1 as S
    n=NF['s1'];sc=S.build('s1',n);t=sc.t
    k=[0,1.2,2.2,3.3,4.8,6.6,8.75]
    cam=orbit(t,k,[-2.6,-2.32,-2.12,-1.95,-1.84,-1.74,-1.66],[1.50,1.42,1.18,.66,.33,.17,.15],[27,33,50,74,86,84,76],[0,0,3,9,12.5,14,15],exit=(8.05,8.85),near=1.,**NIGHT)
    sc.write(cam)
# =================================================== S2 Jantar Mantar (5 s)
def s2():
    n=NF['s2'];sc=Scene('s2',n);t=sc.t;R=36;b0=.0
    base(sc,R,cols=(TEAL,GOLD,GOLD),inl=(TURQ,COBALT,CREAM,WHITE),n=12,Rin=29.5,floor=CREAM)
    G,top,Q,H=C('sam',mon.samrat);lit=lambda t:1.0*smooth((t-1.4)/1.)
    X=Rz(.0)
    sc.put(G,X,[Hinge(b0+.10,1.25,(-24,0,0),(0,1,0),math.radians(62),settle)],glow=lit)
    for i,(m,s) in enumerate(zip(Q,(-1,1))): sc.put(m,X,[Rise(b0+.55+.12*i,1.15,(0,s*4,-21),settle)],tint=.3+.3*i,glow=lit)
    sc.put(top,X,[Rise(b0+1.35,.5,(0,0,6),back),Grow(b0+1.3,.45,(19.4,0,H+1.2))],glow=lit)
    r=sc.proto(mon.rashi(),'rashi')
    for i in range(12):
        a=math.radians(200+i*140/11);x,y=26.0*math.cos(a),26.0*math.sin(a);sc.put(r,T(x,y,0)@Rz(a+1.9),[Rise(b0+.9+i*.07,.55,(0,0,-6),back)])
    ry=sc.proto(mon.ramyantra(),'ry');jp=sc.proto(mon.jaiprakash(),'jp')
    sc.put(ry,T(19,17,0),[Rise(1.5,.7,(0,0,-8),back)]);sc.put(jp,T(-16,-14.5,0)@S(.9),[Rise(1.6,.7,(0,0,-6),back)]);sc.put(jp,T(-20,14.5,0)@S(.9),[Rise(1.7,.7,(0,0,-6),back)])
    # great astrolabe: lid that lifts and hangs behind the sundial like a moon
    b,rt,p=mon.astrolabe(16.5)
    def lift(t):
        k=inout((t-b0-.05)/1.9);e=smooth(k);P=np.stack([26*e,24*e,.6+30*e+7*np.sin(np.pi*e)],1);return bT(len(t),P)@bR((0,0,1),-.80*e)@bR((1,0,0),np.pi/2*smooth((k-.08)/.9))
    sc.put(b,None,[lift],fl=0);sc.put(rt,None,[lift,Spin(0,fn=lambda t:.75*t)]);sc.put(p,None,[lift,Spin(0,fn=lambda t:-.55*t+.4)])
    town(sc,R,seed=2,hseed=12)
    for x,y in((-12,-12),(4,-12),(18,-11)): sc.light((x,y,1.4),(60,36,17),24,lambda t:smooth((t-1.2)/1.))
    sc.light((8,-6,10),(24,14,7),30,lambda t:smooth((t-1.4)/1.))
    k=[0,.5,1.1,1.9,3.2,5.0]
    # key light sweeps like the moving sun so the gnomon shadow travels over the dial
    a=-.95+.75*smooth((t-1.2)/3.6);kd=np.stack([np.cos(a)*.86,np.sin(a)*.86,.42+0*t],1)
    cam=orbit(t,k,[-3.05,-2.98,-2.88,-2.74,-2.58,-2.40],[1.50,1.36,.98,.58,.36,.29],[62,60,72,96,108,103],[0,2,7,16,25,27],tx=[0,0,0,0,0,1],exit=(4.35,5.1),near=8,kd=kd,**NIGHT)
    sc.write(cam)
# =================================================== S3 City Palace (5 s)
def s3():
    n=NF['s3'];sc=Scene('s3',n);t=sc.t;R=36
    base(sc,R,cols=(COBALT,TURQ,GOLD),inl=(TEAL,GOLD,COBALT,WHITE),n=16,Rin=30)
    lit=lambda t:1.0*smooth((t-1.6)/1.);z=0
    for i,(m,h) in enumerate(mon.palace()):
        sc.put(m,T(0,2,z),[Rise(.12+i*.17,1.05,(0,0,-(z+h+7)),settle)],tint=.1*i,glow=lit);z+=h
    w=sc.proto(mon.wing(),'wing')
    sc.put(w,T(20.5,-1,0)@Rz(-np.pi/2),[Rise(1.0,.9,(0,0,-12),settle)],tint=.3,glow=lit);sc.put(w,T(-20.5,-23,0)@Rz(np.pi/2),[Rise(1.1,.9,(0,0,-12),settle)],tint=.6,glow=lit)
    f=sc.proto(mon.feather(31),'feather');N=15
    for i in range(N):
        th0=2*np.pi*i/N-np.pi/2-.0;ph=math.radians(4+i*172/(N-1));th0=th0 if th0<ph+np.pi else th0-2*np.pi
        d=abs(i-(N-1)/2)*.035
        def F(t,th0=th0,ph=ph,d=d,i=i):
            k1=inout((t-.05-d)/1.1);k2=inout((t-.45-d)/1.3);sway=.012*np.sin(t*1.7+i*.6)*smooth((t-2)/1);an=th0*(1-k1)+ph*k1+sway
            P=np.stack([0*t,10.5*k2,.7+.08*(i%3)+2.0*k2],1);return bT(len(t),P)@bR((1,0,0),np.pi/2*k2*(1-.03))@bR((0,0,1),an)
        sc.put(f,None,[F])
    m=M();ring(m,0,3.2,0,1.2,GOLD,48,.2);a=np.linspace(0,np.pi/2,9);revolve(m,(0,0),[(2.6*math.cos(q)+1e-3,1.2+1.6*math.sin(q)) for q in a],COBALT,40);sc.put(m,None,[lambda t:bT(len(t),np.array([0,0,-6.])[None]*inout((t-0.)/.4)[:,None])])
    town(sc,R,seed=3,hseed=13)
    for x in(-13,-4.5,4.5,13): sc.light((x,-9,1.4),(38,22,10),22,lambda t:smooth((t-1.3)/1.))
    sc.light((0,-4,24),(26,15,7),22,lambda t:smooth((t-1.6)/1.))
    for x in(-26,26): sc.light((x,0,3),(10,30,34),34,lambda t:smooth((t-1.)/1.))
    k=[0,.5,1.1,1.9,3.2,5.0]
    cam=orbit(t,k,[-1.2,-1.28,-1.38,-1.48,-1.60,-1.72],[1.50,1.38,1.0,.50,.22,.16],[74,72,82,102,110,104],[0,2,6,12,16.5,18],exit=(4.35,5.1),near=9,**NIGHT)
    sc.write(cam)
# =================================================== S4 Albert Hall (5 s)
def s4():
    n=NF['s4'];sc=Scene('s4',n);t=sc.t;R=37
    base(sc,R,cols=(RED,CREAM,GOLD),inl=(LEAF,CREAM,LEAF,WHITE),n=16,Rin=30.5)
    lit=lambda t:1.0*smooth((t-1.6)/1.);z=0
    for i,(m,h) in enumerate(mon.albert()):
        sg=1 if i%2 else -1
        sc.put(m,T(0,1,z),[Rise(.15+i*.22,1.25,(0,0,-(z+h+9)),settle),Spin(0,fn=lambda t,i=i,sg=sg:sg*np.pi*(1-out3((t-.15-i*.22)/1.45)))],tint=.13*i,glow=lit);z+=h
    lf=M();petal(lf,17,8.6,1.3,TEAL,GOLD,.05,z=.25);lf2=M();petal(lf2,11.5,5.0,1.2,RED,GOLD,.07,z=1.0);P=[sc.proto(lf,'leaf1'),sc.proto(lf2,'leaf2')]
    for i in range(12):
        a=i*np.pi/6
        for k in(0,1):
            tt=.02*i*0+.05*(1-k);A=Rz(a+k*np.pi/12)@T(4.2-1.7*k,0,0)
            def F(t,A=A,tt=tt,k=k): return np.tile(A,(len(t),1,1))@bT(len(t),np.array([11.,0,0])[None]*inout((t-tt)/.75)[:,None])@bR((0,1,0),-1.2*smooth((t-tt)/.5))@bT(len(t),np.array([-26.,0,0])[None]*smooth((t-tt-.18)/.75)[:,None])
            sc.put(P[k],None,[F])
    m=M();ring(m,0,3.4,0,1.6,GOLD,48,.3);ball(m,(0,0,2.0),2.2,CREAM,32);sc.put(m,None,[lambda t:bT(len(t),np.array([0,0,-7.])[None]*inout(t/.4)[:,None])])
    tr=M();tree(tr,(0,0,0),4.6,2.6,np.random.default_rng(3),380);tp=sc.proto(tr,'tr')
    for i in range(26):
        a=i*2*np.pi/26;x,y=27.2*math.cos(a),27.2*math.sin(a)
        if y<-20 and abs(x)<9: continue
        sc.put(tp,T(x,y,0)@Rz(i*1.3)@S(.8+.25*((i*7)%5)/5),[Grow(1.2+.03*i,.5)],tint=(i*.37)%1)
    flock(sc,60,(0,0),27,33,1.7,size=1.25)
    town(sc,R,seed=4,hseed=14)
    for x in(-17,-6,6,17): sc.light((x,-19,1.4),(58,33,15),26,lambda t:smooth((t-1.3)/1.))
    sc.light((0,-6,22),(22,13,6),20,lambda t:smooth((t-1.6)/1.))
    k=[0,.5,1.1,1.9,3.2,5.0]
    cam=orbit(t,k,[-2.6,-2.45,-2.28,-2.10,-1.92,-1.74],[1.50,1.36,.98,.50,.24,.19],[70,68,78,98,106,99],[0,2,5,9,13,14],exit=(4.35,5.1),near=12,**NIGHT)
    sc.write(cam)
# =================================================== S5 Nahargarh (5 s)
def s5():
    import hillf as h
    n=NF['s5'];sc=Scene('s5',n);t=sc.t;R=68
    b,L,xy=nahar_parts();gr=lambda t:out3((t+.05)/1.1)
    # brass collar
    m=M();ring(m,61.5,65.5,-1,.6,COBALT,200);ring(m,65.5,67,-1,1.0,BRASS,200);ring(m,60.8,61.5,-1,1.2,BRASS,200);studs(m,63.5,72,1.1,.6,.5,.6,GOLD);sc.put(m,None,[Spin(-.12)])
    m=M();lathe(m,(0,0),[(61.5,-1.),(0,-1.)],WOOD,128);inlay(m,58,24,z=-.9,cols=(LEAF,OCHRE,RED,WHITE));sc.put(m)
    def up(t): return bT(len(t),np.array([0,0,-3.])[None]*(1-smooth(t/.35))[:,None])@bS(len(t),np.stack([1+0*t,1+0*t,np.maximum(settle((t-.08)/1.2),.01)],1))
    sc.put(b,None,[up])
    N=len(xy)-1
    for m_,k,A,i in L:
        j=min(i,N-i)*1.0;tt=.75+i*(1.75/N)
        sc.put(sc.proto(m_,k),A,[Rise(tt,.42,(0,0,-7.5),back),HID(tt)])
    lit=lambda t:1.0*smooth((t-2.2)/.8)
    for j,(m_,k,A) in enumerate(nahar_palace()): sc.put(sc.proto(m_,k),A,[Rise(1.6+.25*j,.9,(0,0,-15),settle),HID(1.6)],tint=.2+.3*j,glow=lit)
    # torches on the wall
    for i in range(0,N,2):
        p=xy[i];sc.lamps.append((p[0],p[1],float(h.nz(*p))+4.0,17,8.5,2.8,.22,float(SEG['s5'][0]*0+1.1+i*(1.75/N))))
    tr=M();tree(tr,(0,0,0),2.2,1.3,np.random.default_rng(3),120);tp=sc.proto(tr,'tr');r=np.random.default_rng(8);c=0
    while c<520:
        x,y=r.uniform(-58,58,2)
        if math.hypot(x,y)>58: continue
        z=float(h.nz(x,y));u=-x*.38+y*.92+4*math.sin((x*.92+y*.38)*.045)
        if abs(u)<13: continue
        c+=1;sc.put(tp,T(x,y,z-.1)@Rz(r.uniform(0,6))@S(r.uniform(.6,1.3)),[Grow(.8+r.uniform(0,.5),.5)],tint=r.random())
    town(sc,R,seed=5,r1=330,hseed=15,lamps=2600,wall=False)
    z0=float(h.nz(4,-1))
    for x,y in((-6,-13),(6,-10),(16,-6)): sc.light((x,y,float(h.nz(x,y))+3),(46,26,11),24,lambda t:smooth((t-2.0)/.8))
    k=[0,.6,1.3,2.2,3.4,5.0]
    cam=orbit(t,k,[-2.9,-2.75,-2.55,-2.32,-2.02,-1.70],[1.50,1.32,.90,.48,.24,.15],[150,132,118,104,92,82],[0,6,14,25,34,37],tx=[0,0,-2,-2,2,4],ty=[0,0,0,0,0,-1],exit=(4.35,5.1),near=6,kr=60,**NIGHT)
    sc.write(cam)
# =================================================== S6 Jal Mahal (5 s)
def s6():
    n=NF['s6'];sc=Scene('s6',n);t=sc.t
    w=M();lathe(w,(0,0),[(150,0),(0.01,0)],LAKE,128);sc.put(w)
    lit=lambda t:1.0*smooth((t-.9)/1.)
    sink=lambda t:bT(len(t),np.stack([0*t,0*t,-26*(1-out3((t-.1)/1.35))+5.2*np.sin(np.pi*smooth((t-.35)/2.3))**2],1))
    for i,(m,k,A) in enumerate(jal_parts()): sc.put(sc.proto(m,k),None,[sink,(lambda t,A=A:np.tile(A,(len(t),1,1)))],tint=.09*i,glow=lit)
    # floating brass lotus rings
    pe=M();petal(pe,9.5,4.6,1.1,COPPER,GOLD,.06,z=-.1,lift=1.6);pe2=M();petal(pe2,7.0,3.6,1.1,TURQ,GOLD,.08,z=.1,lift=2.2);P=[sc.proto(pe,'pe'),sc.proto(pe2,'pe2')]
    for i in range(20):
        a=i*2*np.pi/20
        for k in(0,1):
            r0=(17.5,12.0)[k]
            def F(t,a=a+k*np.pi/20,r0=r0,k=k):
                e=out3((t-.02)/1.5);cl_=1-e;zz=-5*smooth((t-1.5)/.9);return bR((0,0,1),a+.22*t*(1 if k else -1)*.35+0*t)@bT(len(t),np.stack([r0*(.28+.72*0)+ (r0*.72+13.5+4*k*0)*e+r0*0,0*t,.15+zz],1))@bR((0,1,0),-1.05*cl_)
            sc.put(P[k],None,[F])
    for r0,w_,sp in((44,.7,.10),(52,.45,-.07)):
        m=M();ring(m,r0-w_,r0+w_,-.2,.35,BRASS,200);balls(m,r0,48,.42,.45,GOLD,seg=8);radbox(m,r0+1.2,24,1.6,.22,-.1,.3,BRASS);sc.put(m,None,[Spin(sp),Grow(-.6,1.8,ax=(1,1,0),ease=out3)])
    bo=sc.proto(mon.boat(),'boat')
    for i,(r0,a0,sp) in enumerate(((36,-2.2,.05),(40,-1.0,-.045),(60,-1.7,.03),(66,-.6,-.03),(58,2.6,.03),(48,-1.45,.04))):
        sc.put(bo,None,[lambda t,r0=r0,a0=a0,sp=sp:bT(len(t),np.stack([r0*np.cos(a0+sp*t),r0*np.sin(a0+sp*t),.05+.06*np.sin(t*2+a0)],1))@bR((0,0,1),a0+sp*t+np.pi/2)@bS(len(t),1.5+0*t)])
    lanterns(sc,120,(-75,75,-70,120),1.0,size=1.25,keep=lambda x,y:max(abs(x)/22,abs(y)/17)>1.15 and math.hypot(x,y)<130)
    # shore, town and the ridge behind
    keep=lambda x,y:y<140
    city(sc,152,300,3.7,keep=lambda x,y:y<60,ground=150,seed=6);hills(sc,r0=165,r1=560,h=88,seed=22,low=.5)
    m=M();ring(m,149,151.5,-1,.8,BRASS,256);sc.put(m);[sc.lamps.append((150.5*math.cos(a),150.5*math.sin(a),2.,17,9,3.4,.30,-9.)) for a in np.linspace(0,2*np.pi,150)[:-1]]
    lamps_scatter(sc,1200,156,300,(1.5,7),k=7,keep=lambda x,y:y<60)
    for x in(-15,0,15): sc.light((x,-22,1.2),(44,25,10),26,lambda t:smooth((t-.8)/1.))
    for x,y in((-9.5,0),(9.5,0)): sc.light((x,y,7.),(26,20,8),14,lambda t:smooth((t-1.2)/1.))
    k=[0,.5,1.1,1.9,3.2,5.0]
    cam=orbit(t,k,[-1.15,-1.22,-1.32,-1.44,-1.56,-1.66],[1.50,1.34,.92,.42,.15,.105],[78,76,86,106,113,106],[0,1,3,7,13,16],exit=(4.35,5.1),near=13,wat=lambda t:1.6*np.exp(-t*.8),kcity=.35,kr=46,ap=.006,kc=(1.9,1.45,1.05),fog=.0016)
    sc.write(cam)
# =================================================== S7 Amer Fort (6.25 s)
def s7():
    import hillf as h
    n=NF['s7'];sc=Scene('s7',n);t=sc.t;a=C('amer',h.amer);R=a['R']
    m=M();ring(m,R,R+4.2,-6,.5,RED,220);ring(m,R+4.2,R+5.6,-6,1.0,BRASS,220);studs(m,R+2.1,72,1.1,.6,.5,.5,GOLD);sc.put(m,None,[Spin(-.10)])
    m=M();ring(m,R+5.6,R+16,-3,-2.6,IRON,128);ring(m,R+16,R+17.5,-3,.8,BRASS,220);sc.put(m);g1=M();gear(g1,3.0,26,.45,BRASS);g2=M();gear(g2,2.0,18,.5,COPPER,spokes=5);G=[sc.proto(g1,'g1'),sc.proto(g2,'g2')]
    for i in range(34): a_=i*2*np.pi/34;q=i%2;s=1.55;sc.put(G[q],T((R+10.8)*math.cos(a_),(R+10.8)*math.sin(a_),-1.8+.4*q)@S(s,s,1.4),[Spin((1 if q else -.67)*.9)])
    up=lambda t:bT(len(t),np.array([0,0,-4.])[None]*(1-smooth(t/.35))[:,None])@bS(len(t),np.stack([1+0*t,1+0*t,np.maximum(settle((t-.08)/1.25),.01)],1));m=M();lathe(m,(0,0),[(R,-.6),(0,-.6)],COBALT,128);inlay(m,R*.96,24,z=-.5,cols=(RED,GOLD,TURQ,WHITE));sc.put(m,None,[lambda t:bT(len(t),np.array([0,0,-6.])[None]*smooth((t-.3)/.3)[:,None])])
    sc.put(a['base'],None,[up]);sc.put(a['skirt'],None,[up]);w=M();lathe(w,(0,0),[(R*.995,0),(0.001,0)],WATER);sc.put(w,None,[Rise(.25,.4,(0,0,-6),out3)])
    lit=lambda t:1.25*smooth((t-2.3)/1.1);U=np.array([.5478,.8366]);Vv=np.array([.8366,-.5478])
    prt=a['parts'];s=np.array([c[:2]@U for _,c,_ in prt]);o=(s-s.min())/(s.max()-s.min());d=np.array([c[:2]@Vv for _,c,_ in prt]);dd=(d-d.min())/(d.max()-d.min())
    for i,(p,c,hh) in enumerate(prt): t0_=.60+1.35*o[i]+.35*dd[i]+.12*((i*7)%5)/5;sc.put(p,None,[Rise(t0_,.85,(0,0,-(hh+9)),settle),HID(t0_)],tint=(i*.137)%1,glow=lit)
    gn=a['gnd'];tr=M();tree(tr,(0,0,0),2.0,1.25,np.random.default_rng(3),130);tp=sc.proto(tr,'tr');r=np.random.default_rng(8);cs=np.array([c[:2] for _,c,_ in prt]);k_=0
    occ=np.concatenate([p[0].mean(1)[:,:2][::7] for p,_,_ in prt]);from scipy.spatial import cKDTree;kd=cKDTree(occ)
    while k_<620:
        x,y=r.uniform(-R,R,2)
        if math.hypot(x,y)>R*.97: continue
        z=float(gn(x,y))
        if z<.25 or kd.query([x,y])[0]<1.7: continue
        k_+=1;sc.put(tp,T(x,y,z-.1)@Rz(r.uniform(0,6))@S(r.uniform(.5,1.15)),[Grow(.7+r.uniform(0,.8),.5)],tint=r.random())
    town(sc,R+17.5,seed=7,r1=330,hseed=17,lamps=2200,road_=False)
    L=np.fromfile('/home/claude/amer/bin2/lights.bin','f4').reshape(-1,7);pp=(L[:,:3]-[10,15,0])*.2;kk=np.hypot(pp[:,0],pp[:,1])<R
    for i,(x,y,z) in enumerate(pp[kk][::3]): sc.lamps.append((x,y,z+.15,13,6.8,2.4,.13,2.3+(i%40)*.03))
    cc=np.array([0.,-14.])
    for s_ in(-26,-13,0,13,26): p=U*s_+Vv*1.5+np.array([-3,-9]);sc.light((p[0],p[1],float(gn(*p))+4.5),(26,14.5,5.5),24,lambda t:smooth((t-2.2)/1.))
    sc.pts.append(fireworks(t,[(3.75,(-60,-20,58),17,(1,.55,.18),(1,.9,.6)),(4.06,(-70,8,66),20,(1,.20,.35),(1,.7,.3)),(4.38,(-60,22,54),16,(.25,.8,1),(.9,.95,1)),(4.69,(-70,-10,70),21,(1,.62,.2),(.4,1,.6)),(5.0,(-64,16,68),19,(.9,.3,1),(1,.8,.4)),(5.3,(-66,-22,62),18,(1,.45,.15),(1,.9,.7)),(5.62,(-70,2,72),22,(1,.75,.35),(1,.3,.3))],n=190))
    balloons(sc,[(-34,26,30,.9),(-52,-24,36,1.05),(-20,34,40,.8),(-66,4,44,1.0)],1.6)
    k=[0,.6,1.3,2.3,3.9,6.25]
    cam=orbit(t,k,[.95,.88,.74,.50,.20,.02],[1.50,1.30,.92,.52,.25,.15],[165,150,134,116,101,90],[0,4,8,12,18,22],tx=[0,0,0,-1,-3,-3],ty=[0,0,0,1,0,-2],exit=(5.55,6.4),near=0,kd=(.80,.30,.42),rd=(-.6,-.5,.45),kr=62,ap=.006,kc=(2.0,1.45,.95))
    sc.write(cam)
def gm():
    import dio;from text3d import letters,FD,FC
    segs=['f2','f3','f4','f5','f6','f7','s8'];PADS=[(SEG[q][0]-1,SEG[q][1]+1) for q in segs];fr_=np.concatenate([np.arange(*p) for p in PADS]);n=len(fr_);off=np.concatenate([[0],np.cumsum([b-a for a,b in PADS])]);IS=lambda j:(np.arange(n)>=off[j])&(np.arange(n)<off[j+1]);sc=Scene('gm',n);T_=fr_/FPS;sc.t=T_
    on=dict(hawa=0,samrat=10,palace=16.25,albert=22.5,nahar=28.75,jal=35,amer=41.25);vis={k:HID(v+.5) for k,v in on.items()}
    ts8=SEG['s8'][0]/FPS;gw=lambda k,d:(lambda t:bS(len(t),1+k*settle((t-ts8-1.0-d)/1.2)*np.where(t>ts8+1.0+d,1.,0.)*(1-smooth((t-ts8-6.6)/.6))));dio.diorama(sc,vis,grow=dict(hawa=[gw(.85,.25)],samrat=[gw(.85,.35)],palace=[gw(.95,.45)],albert=[gw(.5,.0)],nahar=[gw(.0,.0)],jal=[gw(.75,.6)],amer=[gw(.12,.7)]));rt,dl,stops,zat=sc.route
    P_=[dio.POS[k] for k in dio.ORDER];Sc=[dio.SC[k] for k in dio.ORDER]
    endR=[76,103,104,99,82,106,90];staR=[27,62,74,70,150,78,165];endA=[-1.66,-2.40,-1.72,-1.74,-1.70,-1.66,.02];staA=[-2.6,-3.05,-1.2,-2.6,-2.9,-1.15,.95]
    cx,cy,RR,AZ,EL,pu,fv,tz=[np.zeros(n) for _ in range(8)];fv[:]=46;EL[:]=1.50;shut=np.ones(n)
    for j,q in enumerate(segs[:-1]):
        a,b=SEG[q];m=IS(j);u=np.clip((np.arange(-1,b-a+1)+.5)/(b-a),1e-4,1-1e-4) if 0 else (np.arange(-1,b-a+1)+.5)/(b-a);e=smooth(u)*.55+u*.45;L0,L1=stops[j],stops[j+1]
        s_=L0+(L1-L0)*inout(u*.98+.01);px,py=np.interp(s_,dl,rt[:,0]),np.interp(s_,dl,rt[:,1]);lin=smooth(u)[:,None];C_=(P_[j][None]*(1-lin)+P_[j+1][None]*lin);w=np.maximum(4*u*(1-u),0)*.8
        cx[m]=C_[:,0]*(1-w)+px*w;cy[m]=C_[:,1]*(1-w)+py*w;h0=(endR[j]+190)*Sc[j];h1=staR[j+1]*Sc[j+1];up_=np.sign(u)*np.abs(u)**1.6;lg=np.log(h0)*(1-up_)+np.log(h1)*up_;far=.18*np.sin(np.pi*u)*(1 if j in(3,4,2) else .4);RR[m]=np.exp(lg+far)
        d=(staA[j+1]-endA[j]+np.pi)%(2*np.pi)-np.pi;AZ[m]=endA[j]+d*smooth(u);pu[m]=s_
    a,b=SEG['s8'];m=IS(6);t=T_[m]-a/FPS;k=[0,.7,1.5,2.5,5.0,6.7,7.5]
    f=lambda v:keys(k,v,t,'c')
    cx[m]=f([P_[-1][0],60,40,22,20,20,20]);cy[m]=f([P_[-1][1],365,200,50,0,-8,-8]);RR[m]=f([(90+190)*Sc[-1],640,860,900,820,765,750]);EL[m]=f([1.50,1.26,.82,.44,.335,.31,.305]);AZ[m]=f([.02-0,-.45,-1.10,-1.50,-1.60,-1.64,-1.645]);fv[m]=f([46,46,48,50,50,50,50]);tz[m]=f([0,0,20,55,62,62,62]);pu[m]=stops[-1]+60
    # last three quarters of a second: dive back to the Hawa Mahal sun
    q=np.clip((t-6.72)/(7.5-6.72),0,1);w=q**2.6;g=lambda A,v:A[m]*(1-w)+v*w
    cx[m]=g(cx,P_[0][0]);cy[m]=g(cy,P_[0][1]);RR[m]=np.exp(np.log(RR[m])*(1-w)+np.log(30.)*w);EL[m]=g(EL,1.50);tz[m]=g(tz,0);AZ[m]=g(AZ,-2.6)
    o=np.stack([cx+RR*np.cos(EL)*np.cos(AZ),cy+RR*np.cos(EL)*np.sin(AZ),tz+RR*np.sin(EL)],1)
    # light that runs along the thread
    ps=np.clip(pu,0,dl[-1]);B=np.zeros((n,1,7),np.float32);B[:,0,0]=np.interp(ps,dl,rt[:,0]);B[:,0,1]=np.interp(ps,dl,rt[:,1]);B[:,0,2]=zat(B[:,0,:2])+2;B[:,0,3:6]=[26,15.5,6.5];B[:,0,6]=np.where(m,0,np.clip(RR*.0085,.5,2.6));sc.pts.append(B)
    # gold lettering
    t0=a/FPS
    ms,wd=letters('जयपुर',FD+'rozha-one-devanagari-400-normal.woff2',215,26,GOLD,BRASS)
    for i,g_ in enumerate(ms):
        if g_ is None: continue
        sc.put(g_,T(20-wd/2,600,150)@Rx(np.pi/2),[Rise(t0+1.55+.12*i,1.0,(0,-430,0),settle)])
    ms,wd=letters('JAIPUR',FC+'cinzel-latin-700-normal.woff2',50,8,GOLD,BRASS,track=.40)
    for i,g_ in enumerate(ms): sc.put(g_,T(20-wd/2,553,38)@Rx(np.pi/2),[Rise(t0+2.05+.07*i,.8,(0,-130,0),settle)])
    pl=M();box(pl,(20,600),(1,0),290,44,-8,86,COBALT);ledge(pl,(-270,556),(310,556),(0,-1),80,7,4,BRASS);ledge(pl,(-270,556),(310,556),(0,-1),-6,5,4,BRASS);studs2=[stud(pl,(20+q*44,555,14),0,0,0,0,GOLD) for q in ()];sc.put(pl)
    for x in(-190,-50,90,230): sc.light((x,455,40),(21000,14000,7600),330,lambda t:smooth((t-t0-1.7)/.8))
    for x in(-160,20,200): sc.light((x,480,46),(6000,3900,2000),200,lambda t:smooth((t-t0-2.1)/.8))
    for k_,(dx,dy,dz,q_,R_) in dict(hawa=(0,-44,22,1500,90),palace=(0,-62,30,2000,110),samrat=(10,-46,26,1100,80),albert=(0,-66,30,2600,120),jal=(0,-60,26,1500,100),nahar=(-10,-60,58,1500,100),amer=(-20,-70,70,2600,150)).items():
        p_=dio.POS[k_];sc.light((p_[0]+dx,p_[1]+dy,dz),(q_,q_*.62,q_*.33),R_,lambda t:smooth((t-t0-1.2)/.8)*(1-smooth((t-t0-6.8)/.4)))
    r=np.random.default_rng(4);kp=sc.proto(mon.kite(),'kite')
    for i in range(40):
        x,y,z=r.uniform(-210,250),r.uniform(-260,130),r.uniform(45,115);ph=r.uniform(0,6);s=r.uniform(7,11.5)
        def F(t,x=x,y=y,z=z,ph=ph): return bT(len(t),np.stack([x+7*np.sin(t*.8+ph),y+5*np.cos(t*.6+ph),z+5*np.sin(t*1.1+ph)],1))@bR((1,0,0),1.0+.25*np.sin(t*1.7+ph))@bR((0,0,1),.5*np.sin(t*1.3+ph))
        sc.put(kp,None,[F,HID(t0+.4),lambda t,s=s:bS(len(t),s+0*t)],tint=r.random(),fl=8|2,glow=2.2)
    balloons(sc,[(-225,330,120,3.6),(262,360,150,3.8),(-190,250,60,2.8),(245,260,70,3.0),(-255,430,190,3.4)],t0)
    sc.pts.append(fireworks(T_,[(t0+2.5+.36*i,(x,y,z),R_,c1,c2) for i,(x,y,z,R_,c1,c2) in enumerate(((-130,640,400,70,(1,.55,.18),(1,.9,.6)),(170,650,430,80,(1,.2,.35),(1,.7,.3)),(20,660,470,90,(.25,.8,1),(1,1,1)),(-170,620,470,70,(.9,.3,1),(1,.8,.4)),(210,620,440,76,(1,.62,.2),(.4,1,.6)),(-60,650,480,84,(1,.35,.15),(1,.9,.6)),(110,650,420,80,(.3,1,.6),(1,.8,.4)),(-150,640,430,80,(1,.5,.2),(1,.2,.4)),(180,640,470,84,(1,.75,.35),(.4,.8,1)),(20,660,440,90,(1,.4,.2),(1,.95,.7))))],n=170,g=16))
    fl=np.where(m,0,1.)
    cam=track(n,ox=o[:,0],oy=o[:,1],oz=o[:,2],tx=cx,ty=cy,tz=tz,fov=fv,zf=RR,ap=np.where(m,.0035,.004),time=T_,pulse=pu,fog=np.where(m,.00022,.0006),kx=cx*0+20,ky=cy*0+100,kr=np.where(m,430,520),kcity=np.where(m,.16,.5),kc=(1.55,1.15,.82),city=np.where(m,.80,1.25),star=1.,dusk=.42,bloom=.6)
    sc.write(cam)
if __name__=='__main__':
    for w in sys.argv[1:]: globals()[w]()

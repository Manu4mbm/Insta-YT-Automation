from kit import *
RG=np.random.default_rng(21)
# =============================================================== JANTAR MANTAR
SL=math.radians(27)
def samrat():
    """Samrat Yantra: gnomon along x (rises to +x), quadrants to +-y"""
    L=44.;H=L*math.tan(SL);x0=-24.;th=1.9
    g=M()
    out=[(x0,0),(x0+L,0),(x0+L,H+1.2),(x0+L-1.6,H+1.2),(x0+L-1.6,H-1.6*math.tan(SL)),(x0,.0+.3)]
    holes=[]
    for zc,xs in((1.0,(6,11,16,21,26,31,36)),(7.2,(19.5,25,30.5,36)),(12.8,(29.5,35.5)),(17.4,(38,))):
        for x in xs:
            if (x-2.2)*math.tan(SL)>zc+3.9: holes.append(archpoly(x0+x,zc,2.1,3.7))
    for y in(-th,th-.9): plate(g,out,holes,y,y+.9,OCHRE,rev=CREAM)
    # stairs between the two walls
    n=74
    for i in range(n):
        x=x0+2+(L-4)*i/n;z=(x-x0)*math.tan(SL)-.9
        if z>.1: box(g,(x+(L-4)/n/2,0),(1,0),(L-4)/n/2,th-.9,max(0,z-1.4),z,CREAM)
    # marble gnomon edges
    a=math.hypot(L,H)
    for y in(-th-.12,th-.98):
        q=[(x0-.2,.3),(x0+L-1.6,H-1.6*math.tan(SL)+.0),(x0+L-1.6,H-1.6*math.tan(SL)+.45),(x0-.2,.75)];plate(g,q,[],y,y+1.1,WHITE)
        for k in range(44): 
            x=x0+1+k*.95;box(g,(x,y+.55),(1,0),.05,.57,(x-x0)*math.tan(SL)+.72,(x-x0)*math.tan(SL)+.80,BRASS)
    box(g,(x0+L+1.4,0),(1,0),1.5,2.3,0,H*.55,OCHRE);ledge(g,(x0+L+2.9,-2.3),(x0+L+2.9,2.3),(1,0),H*.55-.3,.3,.3,CREAM)
    box(g,(x0+L-.6,0),(1,0),2.0,2.1,H-.3,H+1.2,OCHRE);ledge(g,(x0+L-2.6,-2.1),(x0+L+1.4,-2.1),(0,-1),H+.9,.3,.35,CREAM);ledge(g,(x0+L-2.6,2.1),(x0+L+1.4,2.1),(0,1),H+.9,.3,.35,CREAM)
    top=M();chhatri(top,(x0+L-.6,0),1.55,H+1.2,2.0,8,CREAM,dh=1.6,fin=.8,base=.35,colr=.12)
    # quadrants
    Q=[]
    nh=np.array([math.sin(SL),0,-math.cos(SL)]);hh=np.array([math.cos(SL),0,math.sin(SL)]);R=16.5;C=np.array([x0+27,0,27*math.tan(SL)])
    drop=(C+nh*R)[2];C=C+np.array([0,0,-drop-1.2])*0
    for s in(-1,1):
        m=M();ph=np.linspace(math.radians(4),math.radians(84),41);w=2.6
        ctr=C+np.array([0,s*th,0])
        cen=np.array([ctr+R*(np.cos(p)*np.array([0,s,0])+np.sin(p)*nh) for p in ph]);nin=np.array([-(np.cos(p)*np.array([0,s,0])+np.sin(p)*nh) for p in ph])
        off=max(0,-cen[:,2].min()+.6);cen[:,2]+=off
        A=cen-hh*w/2;B=cen+hh*w/2
        def st(a,b,n,mt): m.quads(np.stack([a[:-1],b[:-1],b[1:],a[1:]],1),np.stack([n[:-1],n[:-1],n[1:],n[1:]],1),mt)
        st(A,B,nin,WHITE)
        for f0,f1,mt in((.0,.12,BRASS),(.88,1.,BRASS),(.47,.53,COBALT)): st(A+(B-A)*f0+nin*.05,A+(B-A)*f1+nin*.05,nin,mt)
        for k in range(1,40,2): 
            t=(cen[k+1]-cen[k-1]);t/=np.linalg.norm(t);p=cen[k]+nin[k]*.05;m.quads([[p-hh*w*.38-t*.07,p+hh*w*.38-t*.07,p+hh*w*.38+t*.07,p-hh*w*.38+t*.07]],nin[k],BRASS)
        # supporting masonry with steps on both sides
        for e,n_,wd in((A,-1,1.5),(B,1,1.5)):
            o=hh*n_*wd;E2=e+o
            st(e+nin*.25,E2+nin*.25,nin,CREAM);m.quads(np.stack([E2[:-1]+nin[:-1]*.25,E2[1:]+nin[1:]*.25,E2[1:]*[1,1,0],E2[:-1]*[1,1,0]],1),[n_,0,0],OCHRE);m.quads(np.stack([e[:-1],e[1:],e[1:]+nin[1:]*.25,e[:-1]+nin[:-1]*.25],1),-hh*n_,CREAM)
            for k in range(0,40,2):
                p=(E2[k]+e[k])/2+nin[k]*.25;box(m,p[:2],(1,0),wd*.45,.14,p[2]-.3,p[2]+.32,CREAM)
        # outer wall under the arc top + tower
        ye=cen[0][1];zt=cen[0][2];xe=cen[0][0];o=np.array([0,s])
        facade(m,(xe-4.2,ye+s*.2),(xe+4.2,ye+s*.2),o,0,zt+.4,3,1.5,3.2,1.2,'arch',.5,OCHRE,8,RG,.7);box(m,(xe,ye+s*.15-s*.6),(1,0),4.2,.55,0,zt+.4,OCHRE);box(m,(xe+2.6,ye-s*.2),(1,0),1.7,1.2,0,zt+2.4,OCHRE);box(m,(xe-2.6,ye-s*.2),(1,0),1.7,1.2,0,zt+1.3,OCHRE)
        merlons(m,(xe+.9,ye+s*.9),(xe+4.3,ye+s*.9),zt+2.4,w=.5,h=.6,gap=.1,th=.2,mat=OCHRE);merlons(m,(xe-4.3,ye+s*.9),(xe-.9,ye+s*.9),zt+1.3,w=.5,h=.6,gap=.1,th=.2,mat=OCHRE)
        for x in(xe-2.6,xe+2.6): ledge(m,(x-1.7,ye+s*1.),(x+1.7,ye+s*1.),o,(zt+1.3 if x<xe else zt+2.4)-.3,.25,.25,CREAM)
        Q.append(m)
    return g,top,Q,H
def rashi(mt=OCHRE):
    m=M();L=5.;H=3.1;plate(m,[(-L/2,0),(L/2,0),(L/2,H),(-L/2,.25)],[archpoly(.9,.2,1.0,1.7)],-.45,.45,mt,rev=CREAM);plate(m,[(-L/2,.25),(L/2,H),(L/2,H+.16),(-L/2,.41)],[],-.55,.55,WHITE)
    for s in(-1,1):
        ph=np.linspace(0,np.pi/2,15);R=2.3;c=np.stack([0*ph+.4,s*(.45+R*np.sin(ph)),.25+R*(1-np.cos(ph))],1);n=np.stack([0*ph,-s*np.sin(ph),np.cos(ph)],1);a=c-[.5,0,0];b=c+[.5,0,0];m.quads(np.stack([a[:-1],b[:-1],b[1:],a[1:]],1),np.stack([n[:-1],n[:-1],n[1:],n[1:]],1),WHITE)
        for e,nn in((a,-1),(b,1)): m.quads(np.stack([e[:-1],e[1:],e[1:]*[1,1,0],e[:-1]*[1,1,0]],1),[nn,0,0],mt)
        box(m,(.4,s*(.45+R+.12)),(1,0),.5,.12,0,.25+R,mt)
    return m
def ramyantra():
    m=M();n=12;R=5.;H=4.6
    for i in range(n):
        a=i*2*np.pi/n;e=np.pi/n*.62;ring(m,R-.45,R,0,H,OCHRE,6,.05,a0=a-e,a1=a+e);c=np.array([math.cos(a),math.sin(a)])
        for s in(-1,1):
            p0=c*R+np.array([-c[1],c[0]])*s*0
        box(m,c*(R*.42),c,R*.40,.42,.9,1.2,WHITE);box(m,c*(R*.42),c,R*.40,.30,0,.9,OCHRE)
        for z in(1.2,2.6): pass
    ring(m,R-.55,R+.12,H,H+.35,CREAM,48,.05);ring(m,R-.5,R+.05,0,.3,CREAM,48);revolve(m,(0,0),[(.16,0),(.14,H),(.2,H+.1),(.02,H+.3)],BRASS,10);return m
def jaiprakash():
    m=M();R=3.6;a=np.linspace(0,np.pi/2,12);p=[(R*math.sin(t)+1e-3,.35+R*.55*(1-math.cos(t))) for t in a]
    th=np.linspace(0,2*np.pi,49)
    for (r0,z0),(r1,z1) in zip(p[:-1],p[1:]):
        A=np.stack([r0*np.cos(th),r0*np.sin(th),0*th+z0],1);B=np.stack([r1*np.cos(th),r1*np.sin(th),0*th+z1],1);n=np.cross(A[1]-A[0],B[0]-A[0]);nn=np.stack([-np.cos(th)*(z1-z0),-np.sin(th)*(z1-z0),0*th+(r1-r0)],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        q=np.stack([A[:-1],A[1:],B[1:],B[:-1]],1);N=np.stack([nn[:-1],nn[1:],nn[1:],nn[:-1]],1);k=np.arange(48);g=(k%8)<4;m.quads(q[g],N[g],WHITE);m.quads(q[~g],N[~g],DARKW)
    ring(m,R,R+.9,0,.35+R*.55+.05,OCHRE,48,.06);ring(m,R-.02,R+.25,.3+R*.55,.35+R*.55+.14,BRASS,64,.03);return m
def astrolabe(R=9.):
    """Yantra Raj: great brass astrolabe; plate, zodiac ring (rete), pointer. axis = z, hung upright by the scene"""
    b=M();ring(b,0,R*.86,-.25,0,COBALT,128,.05);ring(b,R*.86,R,-.35,.35,BRASS,160,.1);radbox(b,R*.93,120,R*.05,.05,.33,.42,IRON);radbox(b,R*.925,24,R*.10,.12,.33,.48,GOLD)
    for r0,ox,mt in((.74,0,BRASS),(.52,0,BRASS),(.30,0,BRASS)): ring(b,R*r0-.05,R*r0+.05,0,.07,mt,96,.01)
    for k in range(9):  # almucantar-like circles
        r=R*(.10+.075*k);cy=R*(.30-.045*k)
        if abs(cy)+r<R*.85: ring(b,r-.035,r+.035,0,.06,GOLD,72,.005,c=(0,cy))
    for k in range(12): a=k*np.pi/6;boxes(b,[[math.cos(a)*R*.43,math.sin(a)*R*.43]],[[math.cos(a),math.sin(a)]],R*.42,.03,0,.05,BRASS)
    r=M();ring(r,R*.60,R*.68,.22,.50,GOLD,128,.04,c=(0,R*.12));radbox2=radbox
    for i in range(36):
        a=i*2*np.pi/36;c=np.array([0,R*.12])+R*.64*np.array([math.cos(a),math.sin(a)]);boxes(r,[c],[[math.cos(a),math.sin(a)]],R*.03,.03,.5,.56,IRON)
    ring(r,R*.76,R*.82,.22,.46,GOLD,128,.04)
    for i in range(14):  # flame-shaped star pointers
        a=i*2*np.pi/14+.2;q=M();petal(q,R*.24,R*.09,.35,GOLD,z=.2);r.add(q,T(math.cos(a)*R*.79,math.sin(a)*R*.79,0)@Rz(a+np.pi+.35))
    for i in range(3):
        a=i*2*np.pi/3+.5;boxes(r,[[math.cos(a)*R*.40,math.sin(a)*R*.40]],[[math.cos(a),math.sin(a)]],R*.38,.13,.22,.42,GOLD)
    p=M();plate2=[(-R*.95,0,.18),(R*.95,0,.18)];boxes(p,[[0,0]],[1,0],R*.95,.20,.55,.75,BRASS)
    for s in(-1,1): stud(p,(s*R*.95,0,.55),.7,.45,.5,0,RED)
    ring(p,0,R*.10,.5,1.1,GOLD,48,.08);ball(p,(0,0,1.15),R*.055,RED,16);return b,r,p
# =============================================================== CITY PALACE (Chandra Mahal)
def tier(m,hw,hd,z0,h,n,mat,trim,lit=1.,wn=.62,rail=True,side=None,deep=.35,open_=False,arcw=None):
    """one storey: arcaded box with cornice, eave and railing"""
    side=side or max(1,int(round(n*hd/hw)))
    for a,b,o,k in(((-hw,-hd),(hw,-hd),(0,-1),n),((hw,-hd),(hw,hd),(1,0),side),((hw,hd),(-hw,hd),(0,1),n),((-hw,hd),(-hw,-hd),(-1,0),side)):
        c=np.linalg.norm(np.subtract(b,a))/k;facade(m,a,b,o,z0,z0+h,k,c*wn,h*.62,h*.14,'arch',deep,mat,8,RG,lit,rev=trim)
        ledge(m,a,b,o,z0+h*.10,.10,.10,trim);ledge(m,a,b,o,z0+h-.34,.12,.16,trim);eave(m,a,b,o,z0+h-.05,h*.17+.25,h*.07+.10,mat,br=.7,th=.07)
        t=np.subtract(b,a)/np.linalg.norm(np.subtract(b,a));P=np.asarray(a,float)+t*((np.arange(k+1))*c)[:,None];boxes(m,P+np.asarray(o)*.06,t,.09,.10,z0+.1,z0+h-.3,trim)
        if rail:
            ledge(m,a,b,o,z0+h,.10,.10,trim);ledge(m,a,b,o,z0+h+.55,.10,.10,trim);L=np.linalg.norm(np.subtract(b,a));q=int(L/.45);Q=np.asarray(a,float)+t*((np.arange(q)+.5)*L/q)[:,None];boxes(m,Q+np.asarray(o)*.05,t,.05,.04,z0+h+.1,z0+h+.55,trim)
    poly_flat(m,[(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)],z0+h,mat)
def jhar(m,x,y,z,w,h,o,mat,trim,k=1.):
    """projecting balcony with bangla roof"""
    o=np.asarray(o,float);t=np.array([-o[1],o[0]]);c=np.array([x,y])+o*.6*k;d=.6*k
    for s in(-1,1):
        for e in(-1,1): revolve(m,c+t*s*w*.44+o*e*d*.8,[(.10*k,z),(.07*k,z+.2),(.07*k,z+h*.7),(.11*k,z+h*.75)],trim,8)
    box(m,c,t,w/2,d,z-.25*k,z,mat);ledge(m,c-t*w/2+o*d,c+t*w/2+o*d,o,z+.45*k,.08*k,.08*k,trim);box(m,c+o*d*.95,t,w/2,.04,z,z+.45*k,trim)
    for j in range(3): box(m,np.array([x,y])+o*(.3-.1*j)*k,t,w*(.42-.08*j),(.45-.12*j)*k,z-(.5+.25*j)*k,z-(.25+.25*j)*k,trim if j%2 else mat)
    bangla(m,c,t,w*.5,d,z+h*.76,w*.24,mat,14,.28*k)
    for q in(-1,0,1): finial(m,c+t*q*w*.28,z+h*.76+w*.24*(.62 if q==0 else .5),.32*k)
def palace():
    P=[];CR,TR_=CREAM,RED
    m=M();tier(m,21,6.5,0,5.2,13,CR,PINK,.9,wn=.70,deep=1.0);P.append((m,5.2))
    m=M();tier(m,20,6.0,0,4.8,11,CR,PINK,.9);jhar(m,0,-6.0,1.0,7.0,3.7,(0,-1),CR,PINK,1.5)
    for x in(-13,13): jhar(m,x,-6.0,1.0,4.2,3.4,(0,-1),CR,PINK,1.2)
    P.append((m,4.8))
    m=M();tier(m,15.5,5.2,0,4.0,9,CR,PINK,.9)
    for x in(-18.2,18.2): chhatri(m,(x,-3.8),1.35,0,2.1,8,CR,dh=1.3,fin=.6,base=.25,colr=.10);chhatri(m,(x,3.8),1.35,0,2.1,8,CR,dh=1.3,fin=.6,base=.25,colr=.10)
    jhar(m,0,-5.2,.7,4.4,3.0,(0,-1),CR,PINK,1.15);P.append((m,4.0))
    m=M();tier(m,12.2,4.5,0,3.7,7,CR,PINK,.95)
    for x in(-14.1,14.1): chhatri(m,(x,-3.2),1.15,0,1.8,8,CR,dh=1.15,fin=.55,base=.2,colr=.09)
    P.append((m,3.7))
    m=M();tier(m,8.8,3.8,0,3.4,7,CR,PINK,1.,wn=.68)
    for x in(-10.6,10.6): chhatri(m,(x,-2.6),1.1,0,1.7,8,CR,dh=1.1,fin=.5,base=.2,colr=.09)
    jhar(m,0,-3.8,.6,3.2,2.6,(0,-1),CR,PINK,.95);P.append((m,3.4))
    m=M();tier(m,5.4,3.1,0,3.1,5,CR,PINK,1.,wn=.68)
    for x in(-7.1,7.1): chhatri(m,(x,-2.0),1.05,0,1.6,8,CR,dh=1.05,fin=.5,base=.2,colr=.09)
    P.append((m,3.1))
    m=M();tier(m,3.0,2.2,0,2.6,3,CR,PINK,1.,wn=.68,rail=False);bangla(m,np.array([0,0.]),(1,0),3.0,2.2,2.6,1.7,CR,18,.5)
    for q in(-1,0,1): finial(m,(q*1.6,0),4.25 if q==0 else 4.0,.75)
    for x in(-4.1,4.1): chhatri(m,(x,-1.4),.85,0,1.4,8,CR,dh=.9,fin=.42,base=.15,colr=.07)
    revolve(m,(0,0),[(.05,4.2),(.05,8.2)],BRASS,6);m.tris([[[.05,0,8.1],[2.5,.35,7.55],[.05,0,7.0]]],[0,-1,0],RED);P.append((m,2.6))
    return P
def wing(L=22.):
    """arcaded court range, along +x"""
    m=M();facade(m,(0,0),(L,0),(0,-1),0,4.2,8,1.75,2.9,.2,'arch',.9,PINK,8,RG,.9,rev=WHITE);facade(m,(0,0),(L,0),(0,-1),4.2,7.4,8,1.1,1.9,.6,'arch',.3,PINK,8,RG,.7,rev=WHITE);box(m,(L/2,2.6),(1,0),L/2,2.55,0,7.4,PINK)
    for z in(4.1,7.2,.2): ledge(m,(0,0),(L,0),(0,-1),z,.14,.16,WHITE)
    eave(m,(0,0),(L,0),(0,-1),4.6,1.2,.45,PINK,br=.8);merlons(m,(0,.1),(L,.1),7.4,w=.6,h=.8,gap=.12,th=.2,mat=PINK)
    for x in(2,L-2): chhatri(m,(x,1.8),1.3,7.4,1.8,8,PINK,dh=1.2,fin=.5,base=.2,colr=.09)
    return m
def feather(L=33.):
    """giant peacock feather, along +x in xy plane"""
    m=M();boxes(m,[[L*.42,0]],[1,0],L*.42,.16,-.1,.16,GOLD)
    for i in range(26):  # barbs
        x=L*(.16+.60*i/26);l=2.0+1.5*math.sin(i/26*2.4)
        for s in(-1,1):
            a=s*.62;q=M();petal(q,l,.62,.12,TEAL if i%2 else TURQ,GOLD if i%2 else None,.12);m.add(q,T(x,0,0)@Rz(a))
    c=L*.88
    def oval(a,b,z,mt,h=.12):
        th=np.linspace(0,2*np.pi,41);r=1+.10*np.cos(th);P=np.stack([c+a*np.cos(th)*r,b*np.sin(th)*r,0*th+z],1);C=np.array([c,0,z+h]);t=np.stack([np.tile(C,(40,1)),P[:-1],P[1:]],1);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True);n*=np.sign(n[:,2:3]);m.tris(t,n*[.4,.4,1]/np.linalg.norm(n*[.4,.4,1],axis=1,keepdims=True),mt)
        P0=P-[0,0,.35];nn=np.stack([np.cos(th),np.sin(th),0*th],1);m.quads(np.stack([P0[:-1],P0[1:],P[1:],P[:-1]],1),np.stack([nn[:-1],nn[1:],nn[1:],nn[:-1]],1),mt)
    oval(4.0,2.7,.10,GOLD);oval(3.65,2.40,.22,TEAL);oval(3.0,1.95,.36,BRASS);oval(2.7,1.7,.48,TURQ);oval(1.75,1.2,.62,COBALT,.35)
    m.quads([[[0,-3.2,-.35],[L,-3.2,-.35],[L,3.2,-.35],[0,3.2,-.35]]],[0,0,-1],WOOD) if False else None
    return m
# =============================================================== ALBERT HALL
def albert():
    P=[];W=CREAM;t_=PINK
    m=M();tier(m,19,12,0,6.2,13,W,t_,.9,wn=.66,deep=.8)
    # projecting centre porch and corner pavilions
    q=M();tier(q,4.6,2.4,0,7.4,3,W,t_,1.,wn=.68,deep=.8);m.add(q,T(0,-13.4,0));m.add(q,T(0,13.4,0))
    for sx in(-1,1):
        for sy in(-1,1): q=M();tier(q,3.4,3.4,0,7.2,3,W,t_,.9,wn=.62);chhatri(q,(0,0),2.5,7.2,2.6,8,W,dh=2.5,fin=1.0,base=.4,colr=.17);[chhatri(q,(a*2.6,b*2.6),.62,7.2,1.1,6,W,dh=.62,fin=.32,base=.15,colr=.06) for a in(-1,1) for b in(-1,1)];m.add(q,T(sx*18.4,sy*11.4,0))
    for x in(-3.4,3.4): chhatri(m,(x,-14.4),.95,7.4,1.5,8,W,dh=1.0,fin=.45,base=.2,colr=.09)
    for x in np.linspace(-13,13,7):
        if abs(x)>4: chhatri(m,(x,-11.2),.8,6.2,1.25,6,W,dh=.8,fin=.38,base=.15,colr=.07)
    P.append((m,6.2))
    m=M();tier(m,12.5,8,0,5.2,9,W,t_,.95,wn=.64,deep=.5)
    for sx in(-1,1):
        for sy in(-1,1): chhatri(m,(sx*11.3,sy*6.9),1.7,5.2,2.2,8,W,dh=1.8,fin=.8,base=.3,colr=.13)
    for x in(-6,-2,2,6): chhatri(m,(x,-7.2),.7,5.2,1.1,6,W,dh=.7,fin=.34,base=.12,colr=.06)
    P.append((m,5.2))
    m=M();tier(m,7.6,5.6,0,4.6,7,W,t_,1.,wn=.64)
    for sx in(-1,1):
        for sy in(-1,1): chhatri(m,(sx*6.6,sy*4.6),1.35,4.6,1.9,8,W,dh=1.45,fin=.65,base=.25,colr=.11)
    P.append((m,4.6))
    m=M();tier(m,4.4,3.6,0,3.8,5,W,t_,1.,wn=.66)
    for sx in(-1,1):
        for sy in(-1,1): chhatri(m,(sx*3.7,sy*2.9),.95,3.8,1.5,8,W,dh=1.05,fin=.5,base=.2,colr=.08)
    P.append((m,3.8))
    m=M();octower(m,(0,0),2.5,0,3.4,W,rng=RG,rows=[(.3,3.0,1.1,1.9,.4,'arch',8,.3)],domeh=2.9,fin=1.5);P.append((m,3.4))
    return P
# =============================================================== JAL MAHAL
def jalmahal():
    P=[];W=OCHRE;t_=CREAM;hw,hd=19,14
    m=M();rows=((-13,-8.6),(-8.6,-4.2),(-4.2,.2),(.2,5.6))  # lower floors stay under water
    for a,b,o,k in(((-hw,-hd),(hw,-hd),(0,-1),15),((hw,-hd),(hw,hd),(1,0),11),((hw,hd),(-hw,hd),(0,1),15),((-hw,hd),(-hw,-hd),(-1,0),11)):
        for z0,z1 in rows:
            c=np.linalg.norm(np.subtract(b,a))/k;facade(m,a,b,o,z0,z1,k,c*(.46 if z0>0 else .55),(z1-z0)*.56,(z1-z0)*.2,'arch',.45,W,8,RG,.72 if z0>0 else .35,rev=t_);ledge(m,a,b,o,z1-.3,.18,.22,t_);ledge(m,a,b,o,z0+.15,.12,.14,t_)
        eave(m,a,b,o,5.5,1.05,.35,W,br=.9);ledge(m,a,b,o,6.9,.14,.16,t_)
        box(m,(np.add(a,b))/2+np.asarray(o)*-.15,np.subtract(b,a),np.linalg.norm(np.subtract(b,a))/2,.15,5.6,6.95,W);t=np.subtract(b,a)/np.linalg.norm(np.subtract(b,a));n=30;Q=np.asarray(a,float)+t*((np.arange(n)+.5)*np.linalg.norm(np.subtract(b,a))/n)[:,None];boxes(m,Q+np.asarray(o)*.02,t,.28,.04,5.95,6.6,t_)
    poly_flat(m,[(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)],5.7,GROUND);ring(m,0,8.5,5.7,5.95,CREAM,48);ring(m,0,6.6,5.95,6.05,LEAF,48)
    poly_flat(m,[(-hw+.5,-hd+.5),(hw-.5,-hd+.5),(hw-.5,hd-.5),(-hw+.5,hd-.5)],5.75,STONE)
    P.append(m)
    # corner towers
    tw=M();octower(tw,(0,0),2.7,-13,8.0,W,rng=RG,rows=[(1.0,4.6,1.15,2.3,.5,'arch',8,.3),(5.0,7.8,1.15,1.9,.3,'arch',8,.3)],domeh=2.6,fin=1.2,crown=False);ringbands(tw,(0,0),2.7,(.6,4.6,7.6),t_);chhatri(tw,(0,0),2.45,8.0,2.3,8,W,dh=2.5,fin=1.1,base=.3,colr=.17);P.append(tw)
    # bangla pavilions mid-side
    bp=M()
    for a,b,o in(((-3.6,-1.7),(3.6,-1.7),(0,-1)),((3.6,-1.7),(3.6,1.7),(1,0)),((3.6,1.7),(-3.6,1.7),(0,1)),((-3.6,1.7),(-3.6,-1.7),(-1,0))): k=3 if o[0]==0 else 1;facade(bp,a,b,o,0,3.0,k,1.5,2.2,.1,'arch',.3,W,8,RG,1.,rev=t_);eave(bp,a,b,o,3.05,.7,.3,W,br=9);ledge(bp,a,b,o,2.75,.12,.12,t_)
    bangla(bp,np.array([0.,0.]),(1,0),3.6,1.7,3.0,2.2,W,18,.45)
    for q in(-1,0,1): finial(bp,(q*1.9,0),5.05 if q==0 else 4.75,.7)
    P.append(bp)
    tr=M()
    for a,r in((0,0),(1.2,4.6),(2.5,5.),(3.9,4.4),(5.2,5.0)): tree(tr,(r*math.cos(a),r*math.sin(a),0),5.6,3.4,RG,420)
    P.append(tr);return P
def boat():
    m=M();x=np.linspace(-1,1,13);w=.42*(1-np.abs(x)**2.6)+.02;z=.32+.42*np.abs(x)**2.5
    for s in(-1,1):
        a=np.stack([x*2.1,s*w,z],1);b=np.stack([x*1.8,s*w*.35,0*x-.12],1);m.quads(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1),[0,s*.8,-.1],WOOD);m.quads(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1)[:,::-1],[0,-s*.6,.6],WOOD)
    chhatri(m,(0,0),.46,.05,.75,6,RED,dm=GOLD,dh=.42,fin=.2,base=.05,colr=.04);ball(m,(1.35,0,.62),.09,LAMP,8);ball(m,(-1.35,0,.62),.09,LAMP,8);return m
def lantern():
    m=M();revolve(m,(0,0),[(.36,0),(.50,.35),(.56,.75),(.50,1.08),(.30,1.26),(.01,1.30)],PAPER,12);return m
def kite():
    m=M();q=[[0,.62,0],[-.55,.05,.06],[0,-.55,0],[.55,.05,.06]];m.tris([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],[0,0,1],PAPER);m.tris([[[0,-.55,0],[-.16,-.8,0],[.16,-.8,0]]],[0,0,1],PAPER);return m

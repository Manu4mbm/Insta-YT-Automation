from mon import *; from city import *
import sys
def show(name,parts,R=95,tz=10,az=(-1.9,-1.2),el=.25,fov=40,**k):
    sc=Scene(name,2)
    for m,X in parts: sc.put(m,X,tint=.4)
    g=M();ring(g,0,40,-1,-.01,STONE,96);sc.put(g);g=M();lathe(g,(0,0),[(900,-.5),(40,-.5)],GROUND);sc.put(g)
    cam=track(2);
    for i in range(2):
        o=[R*math.cos(el)*math.cos(az[i]),R*math.cos(el)*math.sin(az[i]),tz+R*math.sin(el)];cam[i,:3]=o;cam[i,3:6]=[0,0,tz]
    cam[:,IX['fov']]=fov;cam[:,IX['zf']]=R;cam[:,IX['ap']]=.003;cam[:,IX['shut']]=0
    for x in(-14,0,14): sc.light((x,-18,1.5),(50,28,13),26)
    sc.write(cam)
w=sys.argv[1]
if w=='jm':
    g,top,Q,H=samrat();P=[(g,None),(top,None),(Q[0],None),(Q[1],None)];r=rashi();ry=ramyantra();jp=jaiprakash()
    P+=[(r,T(-26+i*7,-26,0)@Rz(.3)) for i in range(5)];P+=[(ry,T(28,-14,0)),(jp,T(28,-26,0)),(jp,T(-32,-14,0))];b,rr,p=astrolabe();X=T(8,24,22)@Rx(np.pi/2);P+=[(b,X),(rr,X),(p,X@Rz(.7))]
    show('tm',P,R=100,az=(-2.05,-1.1),el=.3)
if w=='cp':
    P=[];z=0
    for m,h in palace(): P.append((m,T(0,0,z)));z+=h
    wg=wing();P+=[(wg,T(21,-6,0)@Rz(-np.pi/2)),(wg,T(-21,-28,0)@Rz(np.pi/2))]
    f=feather();P+=[(f,T(0,9,2)@Rx(np.pi/2)@Rz(math.radians(6+i*14))) for i in range(13)]
    show('tm',P,R=110,tz=14,az=(-1.75,-1.2),el=.2)
if w=='ah':
    P=[];z=0
    for m,h in albert(): P.append((m,T(0,0,z)));z+=h
    show('tm',P,R=90,az=(-1.9,-1.2),el=.25)
if w=='jl':
    a,tw,bp,tr=jalmahal();P=[(a,None)]+[(tw,T(x*19,y*14,0)) for x in(-1,1) for y in(-1,1)]+[(bp,T(0,-12,5.7)),(bp,T(0,12,5.7)),(bp,T(17,0,5.7)@Rz(np.pi/2)),(bp,T(-17,0,5.7)@Rz(np.pi/2)),(tr,T(-9,0,5.9)),(tr,T(9,0,5.9)@Rz(1)),(boat(),T(-10,-24,0)),(boat(),T(12,-27,0)@Rz(1)),(lantern(),T(3,-24,6))]
    show('tm',P,R=85,tz=5,az=(-1.9,-1.35),el=.18)
if w=='am':
    from hillf import *
    a=amer();P=[(a['base'],None),(a['skirt'],None)]+[(p[0],None) for p in a['parts']];g=M();lathe(g,(0,0),[(a['R'],0),(0.001,0)],WATER);P.append((g,None));print(len(a['parts']))
    show('tm',P,R=float(sys.argv[2]) if len(sys.argv)>2 else 120,tz=8,az=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (-.6,.2),el=.32,fov=40)
if w=='nh':
    from hillf import *
    b,xy=nahar();P=[(b,None)];ws=None
    ws=wallseg();bs=bastion()
    for i in range(len(xy)-1):
        p,q=xy[i],xy[i+1];z0,z1=float(nz(*p)),float(nz(*q));X=np.eye(4);e=q-p;L=np.linalg.norm(e);X[:3,0]=(e[0],e[1],z1-z0);X[:3,1]=(-e[1]/L,e[0]/L,0);X[:3,3]=(p[0],p[1],z0);P.append((ws,X))
        if i%6==0: P.append((bs,T(p[0],p[1],z0)))
    z=float(nz(4,-1))+1.5
    for m,h in madhavendra(): P.append((m,T(4,-1,z)@Rz(.39)));z+=h
    show('tm',P,R=110,tz=14,az=(-1.9,-1.1),el=.3)

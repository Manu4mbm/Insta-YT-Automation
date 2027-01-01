# every label, number, line and card, shot by shot. t = film time in seconds, c = camera (map shots) or picture mapping
import math
from tl import g
CUT=set()
def bind(G): globals().update({k:v for k,v in G.items() if k not in('draw','DR','bind')})
def src(im,n,o=1): lef(im,n,54,1040,o*.95)
def note(im,n,o=1,up=0): w=sp(n)[0].shape[1];lef(im,n,1866-w,1040-up,o*.9)
TAG=[]
def chap(im,n,t,a,b): o=fade(t,a,b,.35);TAG.append((n,54-40*(1-e((t-a)/.4)),o))
def H_(im,n,t,a,b,cx=960,cy=150): cen(im,n,cx,cy,fade(t,a,b),pop(t,a))
ISL=(92.8,10.2);PB=(92.73,11.62);IP=(93.83,6.753);CHE=(80.29,13.09);BKK=(100.5,13.75);KK=(77.55,8.085);KAR=(67.0,24.85);CTG=(91.8,22.3)
CHAIN=[(92.9,13.3),(92.85,12.3),(92.7,11.6),(92.5,10.65),(92.8,9.17),(93.5,8.1),(93.8,7.0)]
def draw(im,n,t,c):
    f=globals().get('d_'+n)
    TAG.clear()
    if f: f(im,t,c)
    for q in TAG: lef(im,q[0],q[1],74,q[2])
def oval(im,c,o,t,col=CY,w=7):
    Q=[]
    a,b=c(92.7,13.9),c(94.0,6.4);m=(a+b)/2;d=(b-a)/2;L=np.hypot(*d);u=d/L;v=A3([-u[1],u[0]]);th=np.linspace(0,2*math.pi,90);Q=m+np.cos(th)[:,None]*u*(L*1.12)+np.sin(th)[:,None]*v*(L*.42);dashes(im,np.vstack([Q,Q[:1]]),1,o,col,w,24,16)
# ---------------- 1
def losses(im,t,T0,o=1):
    for i,(n,a) in enumerate((('x1',g(1,3.75)),('x2',g(1,10.5)),('x3',g(1,14.9)),('x4',g(1,18.1)))):
        k=fade(t,a,g(1,20.2),.22,.25);lef(im,n,70-60*(1-e((t-a)/.3)),640+i*92,k*o)
def d_a1(im,t,c):
    T=lambda x:g(1,x);o=fade(t,T(2.0),T(4.2));oval(im,c,o,t)
    label(im,'isl',c(92.9,13.6),t,T(2.1),T(4.0),-20,-70,False);left(im,.5*e((t-T(3.5))/.4));losses(im,t,0)
def d_a2(im,t,c):
    left(im,.5*fade(t,-1,g(1,13.2)));T=lambda x:g(1,x)
    top(im,.8*fade(t,T(9.8),T(13.2)));o=fade(t,T(10.0),T(12.9));num(im,ind(600000*min(1,.02+.98*so_((t-T(10.0))/1.2))),1180,150,150,o=o)
    if o>0: cen(im,'n6s',1180,262,o)
    losses(im,t,0);note(im,'n_sim')
so_=lambda x:1-(1-max(0,min(1,x)))**2.4
def d_a3(im,t,c): left(im,.6);losses(im,t,0);note(im,'n_ai')
def d_a4(im,t,c): left(im,.6);losses(im,t,0);note(im,'n_ai')
def d_a5(im,t,c): top(im,.9);H_(im,'y47',t,g(1,22.3),g(1,26.5),960,210);src(im,'s_47');note(im,'n_ai')
def d_a6(im,t,c):
    T=lambda x:g(1,x);p=c(*ISL);oval(im,c,1,t,GOLD,6)
    a=T(26.7);o=fade(t,a,T(33));cen(im,'f_gb',420,330,o,pop(t,a));cen(im,'uk',420,460,o)
    a=T(29.9);o=fade(t,a,T(33));cen(im,'f_pk',420,660,o,pop(t,a));cen(im,'pk',420,790,o)
def d_a7(im,t,c): top(im,1);H_(im,'title',t,g(1,32.3),g(1,37.9),960,220);note(im,'n_sim')
# ---------------- 2
def d_b1(im,t,c):
    T=lambda x:g(1,x);top(im,.8);H_(im,'q1',t,T(38.1),T(44.65),960,130);label(im,'kk',c(*KK),t,T(43.1),T(45.5),-30,64,True,RED)
def d_b2(im,t,c):
    T=lambda x:g(1,x);top(im,.5*fade(t,T(44),T(46.5)));label(im,'kk',c(*KK),t,T(42),T(46.4),-30,64,True,RED)
    o=fade(t,T(44.65),T(46.2),.15);cen(im,'no',960,300,o,pop(t,T(44.65)))
    label(im,'ip',c(*IP),t,T(46.9),T(54.2),0,70,True,(120,255,125))
    a=T(50.0);o=fade(t,a,T(54.2));k=e((t-a)/.9)
    if o>0:
        A=c(77.55,8.085);B=c(91.2,8.085);C_=c(80.5,6.753);D_=c(93.83,6.753);dashes(im,np.linspace(A,A+(B-A)*k,40),1,o,CY,5,20,16);dashes(im,np.linspace(D_,D_+(C_-D_)*k,40),1,o,GOLD,5,20,16);pin(im,A,o,RED)
        o2=fade(t,a+.8,T(54.2));p=c(86.4,8.085);q=c(86.4,6.753);poly(im,A3([p,q]),GOLD,5,o2);arrow(im,q,q-p,o2,GOLD,.55);arrow(im,p,p-q,o2,GOLD,.55);cen(im,'k150',q[0],q[1]+62,o2,pop(t,a+.8))
def d_b3(im,t,c):
    T=lambda x:g(1,x);label(im,'svp',c(*PB),t,T(55.9),T(66),330,-6,True,(120,255,125));a=T(60.9);label(im,'che',c(*CHE),t,a,T(66),-40,-58)
    Q=path(c,[CHE,(84,12.1),(89,11.4),(92.2,11.3),PB],140);o=fade(t,a,T(66));dashes(im,Q,e((t-a)/1.7),o,GOLD,7);m=Q[70];cen(im,'sea14',m[0],m[1]+62,fade(t,a+1.0,T(66)),pop(t,a+1.0));src(im,'s_adm')
def d_b4(im,t,c):
    T=lambda x:g(1,x);a=T(65.1);E=T(70.9);label(im,'svp',c(*PB),t,T(50),E,0,78,True,(120,255,125));label(im,'che',c(*CHE),t,T(50),E,-40,-58);label(im,'bkk',c(*BKK),t,a+1.5,E,30,-58,True,GOLD)
    q=np.linspace(c(*PB),c(*CHE),40);dashes(im,q,e((t-a-.2)/.9),fade(t,a,E),WH,5);cen(im,'d1360',*(q[20]+[0,-46]),fade(t,a+1,E))
    q=np.linspace(c(*PB),c(*BKK),40);dashes(im,q,e((t-a-1.9)/.8),fade(t,a+1.8,E),GOLD,8);cen(im,'d870',*(q[20]+[0,-54]),fade(t,a+2.6,E),pop(t,a+2.6))
def d_b5(im,t,c):
    T=lambda x:g(1,x);E=T(76.7);label(im,'gn',c(*IP),t,T(70.9),E,-170,10,True,(120,255,125));label(im,'sum',c(95.5,5.35),t,T(72.8),E,90,64,False);a=T(74.0);o=fade(t,a,E);Q=arc3(c,IP,(95.2,5.75),.45);dashes(im,Q,e((t-a)/.7),o,GOLD,8);m=Q[30];cen(im,'k150b',m[0]+60,m[1]-64,fade(t,a+.5,E),pop(t,a+.5))
def d_b6(im,t,c):
    T=lambda x:g(1,x);right(im,1);a=T(78.5);o=fade(t,a,T(84.4));cen(im,'c836',1540,330,o,pop(t,a));a=T(82.3);o=fade(t,a,T(84.4));cen(im,'c31',1540,640,o,pop(t,a));src(im,'s_adm')
def d_b7(im,t,c): top(im,.9);H_(im,'under',t,g(1,84.6),g(2,.1),960,150)
# ---------------- 3
def gauge(im,t,c,o):
    s=-c.d['sea']*1000
    if o<=.01: return
    x=1770;y0,y1=240,840;k=min(1,s/3300);poly(im,A3([[x,y0],[x,y1]]),(160,120,80),10,o*.8);poly(im,A3([[x,y0],[x,y0+(y1-y0)*k+1]]),CY,10,o)
    for i in range(4): poly(im,A3([[x-16,y0+(y1-y0)*i/3.3],[x+16,y0+(y1-y0)*i/3.3]]),WH,4,o);num(im,f'{i*1000}' if i else '0',x-74,y0+(y1-y0)*i/3.3,34,(255,255,255),o,'M')
    num(im,f'-{int(round(s/50)*50):,} m' if s>25 else '0 m',x-60,y1+70,62,(255,225,90),o)
def d_c1(im,t,c): top(im,.7);H_(im,'drain',t,g(2,.1),g(2,3.6),960,140);gauge(im,t,c,fade(t,g(2,.6),g(2,7.2)));note(im,'n_sim',1,44);note(im,'n_ex')
def d_c2(im,t,c): top(im,.8);H_(im,'mount',t,g(2,7.05),g(2,12.7),960,190);note(im,'n_sim',1,44);note(im,'n_ex');src(im,'s_geo')
def d_c3(im,t,c):
    T=lambda x:g(2,x);a=T(12.8);Q=c.w(A3([c.P(lo,la,.5,h=.2) for lo,la in [(93.6,15.6),(93.1,14.2),(92.85,13),(92.7,11.8),(92.5,10.6),(92.75,9.2),(93.45,8.0),(93.9,6.9),(94.7,5.9),(95.6,5.1)]]));u=np.linspace(0,len(Q)-1,120);Q=np.stack([np.interp(u,range(len(Q)),Q[:,i]) for i in(0,1)],1);k=e((t-a)/3.6);o=fade(t,a,T(17.1));dashes(im,Q,k,o,CY,12,34,20)
    i=max(2,int(119*k));arrow(im,Q[i],Q[i]-Q[i-2],o,CY,1.1);cen(im,'mya',min(1600,Q[0][0]+300),max(90,Q[0][1]+50),fade(t,a,T(17.1)));cen(im,'suma',min(1640,Q[-1][0]+250),min(900,Q[-1][1]-60),fade(t,T(15.4),T(17.1)));note(im,'n_sim',1,44);note(im,'n_ex')
def d_c4(im,t,c): top(im,.8);H_(im,'peaks',t,g(2,17.1),g(2,21.3),960,170);note(im,'n_sim',1,44);note(im,'n_ex')
def d_c5(im,t,c):
    T=lambda x:g(2,x);top(im,.7);label(im,'and',c(92.5,11.3),t,T(21.3),T(31.4),40,-90,False);label(im,'nic',c(92.8,9.17),t,T(22.2),T(31.4),-60,-90,False);H_(im,'ten',t,T(25.0),T(31.4),960,130)
    a=T(26.8);o=fade(t,a,T(31.4));A,B=c(92.55,10.5,.1,h=0),c(92.78,9.27,.1,h=0);m=(A+B)/2;k=e((t-a)/.6);P,Q=m+(A-m)*k,m+(B-m)*k;poly(im,A3([P,Q]),GOLD,7,o);arrow(im,P,A-m,o,GOLD,.8);arrow(im,Q,B-m,o,GOLD,.8);cen(im,'k150c',m[0],m[1]-62,o,pop(t,a));a=T(29.2);cen(im,'m700',m[0],m[1]+74,fade(t,a,T(31.4)),pop(t,a));note(im,'n_sim',1,44);note(im,'n_ex')
def d_c6(im,t,S):
    T=lambda x:g(2,x);p=lambda x,y:A3(S(x*2048,y*1152));top(im,.55*fade(t,T(31.3),T(33.9)));H_(im,'how',t,T(31.5),T(33.7),960,130);note(im,'n_ai');src(im,'s_geo')
    a=T(33.9);o=fade(t,a,T(50.5))
    for i in range(4):     # plate sliding down
        u=((t*.16+i/4)%1);x=.05+.40*min(1,u/.55) if u<.55 else .45+.42*(u-.55)/.45;y=.335+.0*u if u<.35 else (.335+.06*((u-.35)/.2)**1.6 if u<.55 else .395+.42*((u-.55)/.45)**1.08);al=min(1,u/.1,(1-u)/.1);u2=u+.01;x2=.05+.40*min(1,u2/.55) if u2<.55 else .45+.42*(u2-.55)/.45;y2=.335 if u2<.35 else (.335+.06*((u2-.35)/.2)**1.6 if u2<.55 else .395+.42*((u2-.55)/.45)**1.08);q=p(x,y);arrow(im,q,p(x2,y2)-q,o*al,CY,1.5)
    label(im,'pl1',p(.15,.335),t,T(33.9),T(50.5),0,-74,False);label(im,'pl2',p(.72,.27),t,T(35.8),T(46.4),0,0,False)
    a=T(39.6);o=fade(t,a,T(46.4));q=p(.49,.24);poly(im,q+A3([[math.cos(h)*215,math.sin(h)*112] for h in np.linspace(0,6.283,70)])*(1+.02*math.sin(t*5)),GOLD,7,o,True);label(im,'heap',p(.49,.08),t,a+2.6,T(46.4),0,0,False)
    label(im,'fire',p(.83,.50),t,T(46.9),T(50.5),0,0,False)
def d_c7(im,t,c):
    T=lambda x:g(2,x);q=c(93.858,12.278,0,h=.35);label(im,'bar',q,t,T(50.6),T(56.3),0,-86,False);src(im,'s_bar');note(im,'n_sim',1,44);note(im,'n_ex')
    a=T(53.9);o=fade(t,a,T(60.3));x=q[0]+370;y1=c(93.858,12.278,0,h=-2.0)[1]+70;y0=c(93.858,12.278,0,h=.33)[1];k=e((t-a)/.8);poly(im,A3([[x,y1],[x,y1+(y0-y1)*k]]),GOLD,7,o);arrow(im,(x,y1+(y0-y1)*k),(0,-1),o,GOLD,.8);arrow(im,(x,y1),(0,1),o,GOLD,.8);poly(im,A3([[x-360,y0],[x+30,y0]]),WH,3,o*.6);lef(im,'m2',x+44,(y0+y1)/2,fade(t,a+.5,T(60.3)),pop(t,a+.5))
    a=T(57.2);o=fade(t,a,T(60.3));w=c(93.858,12.278,0,h=0);z=c(93.858,12.278,0,h=.35);xx=q[0]-330;poly(im,A3([[xx,w[1]+14],[xx,z[1]]]),CY,7,o);poly(im,A3([[xx-26,w[1]+14],[q[0]-120,w[1]+14]]),CY,4,o);cen(im,'m300',xx-60,z[1]-58,o,pop(t,a))
def d_c8(im,t,S): bot(im,.9);H_(im,'sep25',t,g(2,60.3),g(2,64),960,900);note(im,'n_ai');src(im,'s_bar')
def d_c9(im,t,c):
    T=lambda x:g(2,x);label(im,'nic',c(93.6,8.3),t,T(64.3),T(70),-560,-150,False);a=T(66.9);o=fade(t,a,T(70),.12);cen(im,'sold',960,560,o,2.2-1.2*e((t-a)/.18));top(im,.8);H_(im,'who',t,T(68.0),T(70),960,130)
def d_c10(im,t,c): top(im,.9);H_(im,'lose',t,g(2,72.0),g(3,.1),960,150);note(im,'n_sim')
# ---------------- 4
def d_d1(im,t,c):
    T=lambda x:g(3,x);right(im,1);chap(im,'ch1',t,T(.2),T(10));a=T(3.6);cen(im,'a8',1490,420,fade(t,a,T(10.1)),pop(t,a));src(im,'s_adm')
def d_d2(im,t,c):
    T=lambda x:g(3,x);chap(im,'ch1',t,T(-3),T(21.2));a=T(13.0);o=fade(t,a,T(21.2));A=c(92.2,10.9);B=c(88.95,10.9);k=e((t-T(12.2))/2.6);P=A+(B-A)*k;poly(im,A3([A,P]),GOLD,6,o);arrow(im,P,B-A,o,GOLD,.8);arrow(im,A,A-B,o,GOLD,.8);m=(A+B)/2;cen(im,'k370',max(430,m[0]-120),m[1]-60,o,pop(t,a));bot(im,.9*fade(t,T(17.4),T(21.2)));cen(im,'hak',960,930,fade(t,T(17.4),T(21.2)));note(im,'n_zone')
def d_d3(im,t,c):
    T=lambda x:g(3,x);chap(im,'ch1',t,T(-3),T(33));left(im,.9);a=T(26.9);o=fade(t,a,T(32.5));num(im,ind(600000*so_((t-a)/1.3)),440,430,150,o=o);cen(im,'n6s',440,560,o);a=T(29.9);cen(im,'x70',440,690,fade(t,a,T(32.5)),pop(t,a));src(im,'s_sea');note(im,'n_zone')
RAJ=None
def raj():
    global RAJ
    if RAJ is None:
        import json,os
        p='out/raj.json'
        RAJ=A3(json.load(open(p)))
    return RAJ
def d_d4(im,t,c):
    T=lambda x:g(3,x);left(im,1);left(im,.9);chap(im,'ch1',t,T(-3),T(41.3));a=T(32.6);o=fade(t,a,T(35.3)+.2)
    R=raj();
    if o>0:
        k=1.0
        q=R*190+[250,420];fillp(im,q,(70,160,255),o);poly(im,q,WH,4,o,True,False)
        o2=fade(t,a+.5,T(35.5));q=R*190+[610,420];x1=q[:,0].min()+.75*(q[:,0].max()-q[:,0].min());m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[q.astype(np.int32)],255,cv2.LINE_AA);poly(im,q,(150,150,150),2,o2*.7,True,False);m[:,int(x1):]=0;r=im[240:620,400:830];mm=(m[240:620,400:830,None]/255.*o2);r[:]=(r*(1-mm)+A3([70,160,255])*mm).astype(np.uint8);cen(im,'raj',430,690,fade(t,a+.3,T(35.5)),pop(t,a+.3))
    a=T(36.2);o=fade(t,a,T(41));donut(im,410,450,170,.30*e((t-a)/1.0),o,GOLD,56);num(im,f'{int(30*e((t-a)/1.0))}%',410,450,96,o=o);cen(im,'p30',410,740,o);src(im,'s_sea');note(im,'n_zone')
def d_d5(im,t,c):
    T=lambda x:g(3,x);chap(im,'ch1',t,T(-3),T(60));E=T(55.4);label(im,'ind_',c(90.6,9.8),t,T(41.2),E,0,0,False);label(im,'indo',c(97.3,4.3),t,T(43.9),T(60),0,0,False);label(im,'thai',c(99.2,8.9),t,T(44.9),T(60),60,0,False)
    top(im,.7);H_(im,'nei',t,T(45.3),T(47.4),1060,120)
    a=T(50.4);p=c(95.53,7.785);o=fade(t,a,T(56.4));r=1+.35*((t*1.3)%1)
    if o>0: poly(im,p+A3([[math.cos(h)*46*r,math.sin(h)*40*r] for h in np.linspace(0,6.283,50)]),GOLD,5,o*(1.35-r)/.35*.9,True);pin(im,p,o,RED,12)
    cen(im,'p78',min(1330,max(560,p[0])),p[1]+84,fade(t,a+.3,E+.3),pop(t,a+.3))
    for i,(n,x) in enumerate((('f_in',-190),('f_id',0),('f_th',190))): cen(im,n,min(1330,max(560,p[0]))+x,p[1]+196,fade(t,a+.6+.25*i,E+.3),.8*pop(t,a+.6+.25*i))
    H_(im,'nop',t,T(56.3),T(60),1060,120);src(im,'s_78',fade(t,T(47),T(56)));note(im,'n_zone',fade(t,T(40),T(55)))
# ---------------- 5
LANE=[(104.3,1.15),(103.3,1.35),(102.2,2.05),(101.2,2.85),(100.3,3.8),(99.2,4.9),(98.0,5.75),(96.6,6.12),(95.2,6.12),(93.9,6.06),(91.5,5.85),(87,5.6),(81,5.4),(76,6.6)]
def d_e1(im,t,c): T=lambda x:g(3,x);chap(im,'ch2',t,T(60),T(64.2));label(im,'mal',c(100.3,3.9),t,T(62.4),T(64.3),0,0,False);ships(im,path(c,LANE,200),t,.9*fade(t,T(61),T(90)),64)
def d_e2(im,t,S):
    T=lambda x:g(3,x);chap(im,'ch2',t,T(50),T(74));top(im,.9);bot(im,.8*fade(t,T(70.2),T(74)));a=T(66.0);o=fade(t,a,T(74));num(im,ind(102500*so_((t-a)/1.8))+'+',960,190,170,o=o);cen(im,'shp',960,318,o);H_(im,'m5',t,T(70.3),T(74),960,900);src(im,'s_mal');note(im,'n_ai')
def d_e3(im,t,c):
    T=lambda x:g(3,x);chap(im,'ch2',t,T(50),T(90));ships(im,path(c,LANE,200),t,1,70);left(im,.9*fade(t,T(74.5),T(81.2)));a=T(77.5);o=fade(t,a,T(81.3));donut(im,350,430,160,.29*e((t-a)/1),o,GOLD,52);num(im,f'{int(round(29*e((t-a)/1)))}%',350,430,92,o=o);cen(im,'p29',350,710,o)
    a=T(81.2);o=fade(t,a,T(86))
    if o>0: Q=path(c,[(104.3,1.15),(105.3,3.2),(107.2,7),(108.6,11),(109.8,15)],60);dashes(im,Q,e((t-a)/1.3),o,GOLD,9);cen(im,'cjk',1560,150,o,pop(t,a))
    src(im,'s_mal')
def d_e4(im,t,c):
    T=lambda x:g(3,x);chap(im,'ch2',t,T(50),T(102.5));P=[(99.2,4.9),(98.0,5.72),(96.6,6.10),(95.2,6.12),(93.9,6.09),(91.5,5.95),(88.6,5.8)];ships(im,path(c,P,160),t,1,30,.030);top(im,.8);H_(im,'six',t,T(93.9),T(102.4),1060,150);label(im,'gn',c(93.8,7.05),t,T(91.4),T(102.5),-210,0,False);label(im,'sum',c(95.5,5.35),t,T(92.2),T(102.5),110,40,False)
    a=T(97.9);o=fade(t,a,T(102.5));A,B=c(*IP),c(93.9,6.09);k=e((t-a)/.5);Q=A+(B-A)*k;poly(im,A3([A,Q]),GOLD,7,o);arrow(im,Q,B-A,o,GOLD,.7);cen(im,'nm40',max(380,A[0]-400),(A[1]+B[1])/2+34,fade(t,a+.3,T(102.5)),pop(t,a+.3));src(im,'s_six')
BASES=[(92.73,11.62),(92.82,9.17),(93.92,7.0)]
def d_e5(im,t,c):
    T=lambda x:g(3,x);chap(im,'ch2',t,T(50),T(115.6));radar(im,c,t,BASES,260,(150,255,120),.9*fade(t,T(103),T(116)));top(im,.9);H_(im,'cmd',t,T(103.2),T(115.5),1170,150);right(im,.8*fade(t,T(108),T(116)))
    for i,a in enumerate((T(109.3),T(110.5),T(111.9))): cen(im,f'i{i+1}',1180+i*250,610,fade(t,a,T(115.5)),pop(t,a))
    src(im,'s_cmd')
def redrings(im,c,t,o):
    if o<=.01: return
    for lo,la in BASES[:1]+BASES[2:]:
        for i in range(4): u=((t/2.6)+i/4)%1;poly(im,ring(c,lo,la,1000*u+4),(50,50,255),6,o*(1-u)**1.1*.95,True,False)
def d_e6(im,t,c):
    T=lambda x:g(3,x);redrings(im,c,t,fade(t,T(117.5),T(126)));top(im,.9);H_(im,'rev',t,T(115.5),T(125.1),960,150);o=fade(t,T(121.5),T(125.1))
    for i,(p,q) in enumerate((((92.5,12.6),(83.6,17.7)),((92.4,11.6),(80.9,13.2)),((92.6,13.2),(88.2,21.4)))):
        a=T(121.6)+i*.3;Q=arc3(c,p,q,.7);k=e((t-a)/.8);dashes(im,Q,k,o,(70,70,255),9);j=max(2,int(59*k))
        if k>.05: arrow(im,Q[j],Q[j]-Q[j-2],o,(70,70,255),1.)
    note(im,'n_sim')
def d_e7(im,t,c):
    top(im,1);a=g(3,125.9);H_(im,'whose',t,a,g(4,.1),960,140);oval(im,c,fade(t,a,g(4,.1)),t,GOLD,6)
# ---------------- 6
def d_f1(im,t,S): T=lambda x:g(4,x);top(im,1);bot(im,.5);a=T(2.4);o=fade(t,a,T(7.1));H_(im,'den',t,a,T(7.1),960,170);cen(im,'f_dk',960,400,o,1.15*pop(t,a+.2));note(im,'n_ai')
def d_f2(im,t,S): T=lambda x:g(4,x);top(im,.9);H_(im,'y1025',t,T(11.2),T(16.8),960,200);note(im,'n_ai');src(im,'s_cho')
def d_f3(im,t,S): T=lambda x:g(4,x);bot(im,1);H_(im,'thj',t,T(18.8),T(25.1),960,880);note(im,'n_ai');src(im,'s_cho')
def d_f4(im,t,S): T=lambda x:g(4,x);top(im,1);H_(im,'y1756',t,T(26.6),T(31.6),960,190);H_(im,'fred',t,T(31.9),T(35.4),960,150);note(im,'n_ai');src(im,'s_dan')
def d_f5(im,t,S): T=lambda x:g(4,x);top(im,.9);H_(im,'fev',t,T(35.5),T(42.1),960,170);note(im,'n_ai');src(im,'s_dan')
def flagpole(im,n,p,o,u,s=1.):
    if o<=.01: return
    h=250*s*u;poly(im,A3([p,[p[0],p[1]-h]]),(235,240,245),9,o);cen(im,n,p[0]+108*s,p[1]-h+70*s,o,s)
def d_f6(im,t,c):
    T=lambda x:g(4,x);right(im,.9);p=c(93.8,7.05);a=T(44.3);flagpole(im,'f_at',p,fade(t,a,T(50.0),.15),e((t-a)/.5) if t<T(48.6) else 1-.75*e((t-T(48.6))/1.2));H_(im,'y1778',t,a,T(50.1),1430,300);a=T(50.4);o=fade(t,a,T(54.6));H_(im,'y1860',t,a,T(54.6),1330,300);cen(im,'f_it',1330,560,o,pop(t,a+.3));note(im,'n_flag');src(im,'s_dan')
def d_f7(im,t,S):
    T=lambda x:g(4,x);bot(im,1,420);bot(im,.5,420);H_(im,'y1868',t,T(55.5),T(60.3),800,870);a=T(59.0);o=fade(t,a,T(60.9),.12);cen(im,'sold',1400,600,o,(2.0-1.15*e((t-a)/.18)));note(im,'n_ai');src(im,'s_dan')
def d_f8(im,t,c):
    T=lambda x:g(4,x);top(im,.9);H_(im,'deal',t,T(60.3),T(66),960,130)
    for i,n in enumerate(('f_dk','f_at','f_gb','f_it')):
        a=T(60.5)+i*.45 if i<3 else T(63.9);o=fade(t,a,T(66.1));x=430+i*350;cen(im,n,x,880,o*(1 if i==3 or t<T(63.8) else .45),(1.15 if i==3 else .95)*pop(t,a))
        if i<2: arrow(im,(x+178,880),(1,0),o*.9,GOLD,.9)
    o=fade(t,T(64.0),T(66.1));p=c(93.8,7.05);flagpole(im,'f_it',p,o,e((t-T(64.0))/.5),.9);num(im,'?',p[0]+250,p[1]-150,150,o=o);note(im,'n_flag');note(im,'n_sim',1,44)
def d_g1(im,t,c): T=lambda x:g(4,x);chap(im,'ch3',t,T(66.2),T(71.6));label(im,'svp',c(*PB),t,T(66.6),T(71.6),0,70,True,(120,255,125));bot(im,.4)
def d_g2(im,t,S):
    T=lambda x:g(4,x);chap(im,'ch3',t,T(50),T(83.7));top(im,.7);H_(im,'y58',t,T(71.7),T(77.5),1060,190);a=T(81.7);cen(im,'kala',1060,300,fade(t,a,T(83.7),.5),1.06-.06*e((t-a)/1.2));note(im,'n_ai');src(im,'s_jail')
# wing tips of the jail picture, picture fractions
WING=[(.50,.055),(.745,.215),(.835,.52),(.628,.775),(.372,.775),(.155,.50),(.255,.185)]
def d_g3(im,t,S):
    T=lambda x:g(4,x);top(im,.75);chap(im,'ch3',t,T(50),T(90));H_(im,'cel',t,T(84.0),T(90.3),960,160);a=T(90.6);C0=A3(S(.497*2048,.345*1152));o=fade(t,a,T(95.6))
    for i,(x,y) in enumerate(WING):
        k=e((t-T(92.2)-i*.20)/.4);q=A3(S(x*2048,y*1152))
        if k>0: poly(im,A3([C0,C0+(q-C0)*k]),GOLD,8,o*.9);num(im,str(i+1),*(q+(q-C0)/np.hypot(*(q-C0))*4),70,(255,255,255),o*k)
    bot(im,.9*o);cen(im,'w7',960,1000,fade(t,T(92.4),T(95.6)));note(im,'n_ai',1,0);src(im,'s_jail',1-o)
def d_g4(im,t,S):
    T=lambda x:g(4,x);top(im,.9);right(im,.5);H_(im,'c700',t,T(95.7),T(100.9),1010,170)
    for i,a in enumerate((T(100.7),T(102.1),T(104.1),T(105.6))): cen(im,f'nm{i}',1330,330+i*128,fade(t,a,T(107.1),.4))
    note(im,'n_ai');src(im,'s_jail')
def d_g5(im,t,S):
    T=lambda x:g(4,x);top(im,.9);H_(im,'mon',t,T(107.2),T(109.4),960,140);H_(im,'other',t,T(110.4),T(117.2),960,170);a=T(117.9);shade(im,.45*fade(t,a-.3,g(5,.1)));cen(im,'pass',960,560,fade(t,a,g(5,.1),.2),1.15*pop(t,a));note(im,'n_ai')
# ---------------- 7
def d_h1(im,t,S): top(im,.95);H_(im,'y42',t,g(5,.3),g(5,7.3),960,200);note(im,'n_ai')
def d_h2(im,t,S): bot(im,1,420);H_(im,'y43',t,g(5,7.6),g(5,14.6),960,860);note(im,'n_ai');src(im,'s_43')
def d_h3(im,t,c): T=lambda x:g(5,x);label(im,'sha',c(92.8,12.2),t,T(16.6),T(18.8),-330,0,False);label(im,'swa',c(93.4,8.0),t,T(17.3),T(18.8),-330,0,False);src(im,'s_43')
def d_h4(im,t,S): T=lambda x:g(5,x);top(im,1);cen(im,'paper',960,150,fade(t,T(22.6),T(30)));cen(im,'real',960,260,fade(t,T(26.0),T(30)));note(im,'n_ai');src(im,'s_43')
def d_h5(im,t,S): T=lambda x:g(5,x);top(im,1);cen(im,'y44',1320,160,fade(t,T(31.2),T(47.4),.6,.6));cen(im,'p44',1320,300,fade(t,T(36.4),T(43.7),.6,.5));cen(im,'homf',1320,290,fade(t,T(43.8),T(47.4),.6,.5));note(im,'n_ai');src(im,'s_43')
def d_i1(im,t,S): T=lambda x:g(5,x);top(im,1);H_(im,'y47b',t,T(47.6),T(57.9),960,200);a=T(58.6);o=fade(t,a,T(64.3));cen(im,'f_gb',960,150,o,pop(t,a));cen(im,'mod',960,330,o);note(im,'n_ai');src(im,'s_47')
def d_i2(im,t,c):
    T=lambda x:g(5,x);top(im,.8);H_(im,'air',t,T(64.3),T(68.5),960,130);a=T(64.9);o=fade(t,a,T(68.5));Q=np.vstack([arc3(c,(66.5,19.5),PB,2.6,120),arc3(c,PB,(104,1.3),1.6),arc3(c,(104,1.3),(108.5,-8),1.)]);k=e((t-a)/2.4);dashes(im,Q,k,o,GOLD,9);j=max(2,int(239*k));arrow(im,Q[j],Q[j]-Q[j-2],o,GOLD,1.1);pin(im,c(*PB),o,(120,255,125));cen(im,'brit',330,300,o);cen(im,'aus',1480,940,fade(t,T(65.4),T(68.5)))
def card(im,n,t,a,b,cx,cy): o=fade(t,a,b,.2);cen(im,n,cx,cy+50*(1-e((t-a)/.35)),o,pop(t,a))
def d_i3(im,t,S): card(im,'news',t,g(5,68.6),g(5,73.6),960,520);note(im,'n_para');src(im,'s_47')
def d_i4(im,t,S): card(im,'tel1',t,g(5,73.7),g(5,79.6),960,520);note(im,'n_para');src(im,'s_47')
def d_i5(im,t,c):
    T=lambda x:g(5,x);E=T(103);label(im,'kar',c(*KAR),t,T(83.9),E,0,-58,True,GRN);label(im,'ctg',c(*CTG),t,T(84.6),E,0,-58,True,GRN);cen(im,'f_pk',*(c(*KAR)+[-150,70]),fade(t,T(80.6),T(90)),.7*pop(t,T(80.6)));bot(im,.8);cen(im,'coal',1330,985,fade(t,T(86.2),T(89.9)));cen(im,'neh',1400,985,fade(t,T(90.4),T(100)))
    Q=path(c,[KAR,(66.4,22.5),(69.5,18.5),(72.5,14),(74.8,9.5),(77.3,6.6),(80.2,5.4),(82.3,6.3),(84.5,10),(87.5,15),(90.3,19.5),CTG],240);a=T(95.9);o=fade(t,a,E);k=.30*e((t-a)/1.4)+.25*e((t-T(97.5))/1.1)+.45*e((t-T(98.8))/1.4);dashes(im,Q,k,o,GOLD,10)
    j=max(2,int(239*k))
    if k>.02: arrow(im,Q[j],Q[j]-Q[j-2],o,GOLD,1.2)
    a=T(100.3);o=fade(t,a,E);A=c(86.6,13.5);B=c(92.5,12.2);u=e((t-a)/.6);poly(im,A3([A,A+(B-A)*u]),RED,8,o);arrow(im,A+(B-A)*u,B-A,o,RED,.9);arrow(im,A,A-B,o*u,RED,.9);m=(A+B)/2;cen(im,'far',m[0],m[1]+74,fade(t,a+.5,E),pop(t,a+.5));oval(im,c,o,t,CY,5);src(im,'s_47',1-fade(t,T(86),T(100)))
def d_i6(im,t,S): card(im,'tel2',t,g(5,103),g(5,106.7),960,520);note(im,'n_para');src(im,'s_47')
def d_i7(im,t,c): T=lambda x:g(5,x);top(im,1,360);H_(im,'dec',t,T(107.4),T(113.0),960,150);a=T(113.0);oval(im,c,fade(t,a,g(6,.1)),t,GOLD,7);label(im,'isl',c(93.2,9.2),t,a,g(6,.1),-320,0,False);cen(im,'f_in',*(c(93.2,9.2)+[-320,-120]),fade(t,a,g(6,.1)),pop(t,a));src(im,'s_47')
# ---------------- 8
def d_j1(im,t,c):
    T=lambda x:g(6,x);chap(im,'ch4',t,T(.1),T(33.7));top(im,.7);H_(im,'claim',t,T(1.0),T(6.0),1100,130);H_(im,'rec',t,T(6.1),T(8.9),1100,130);label(im,'coco',c(93.37,14.12),t,T(7.4),T(33.6),300,-10,True,GOLD);label(im,'nand',c(92.95,13.2),t,T(9.3),T(12.5),-380,-60,False);bot(im,.95*fade(t,T(12),T(33.7)))
    for i,(n,a) in enumerate((('t82',T(12.6)),('t37',T(17.0)),('t47',T(24.0)))): cen(im,n,370+i*590,880,fade(t,a,T(33.6)),pop(t,a))
    H_(im,'selth',t,T(28.5),T(33.6),1060,130);src(im,'s_coco',1-fade(t,T(12),T(33.7)));lef(im,'s_coco',54,1040,fade(t,T(12),T(33.6))*.95)
def d_k1(im,t,c):
    T=lambda x:g(6,x);top(im,.9)
    for i,(n,a) in enumerate((('f_gb',T(34.9)),('f_dk',T(35.6)),('f_jp',T(36.4)),('f_in',T(37.1)))): cen(im,n,330+i*420,540,fade(t,a,T(38.5)),1.1*pop(t,a))
def d_k2(im,t,S):
    T=lambda x:g(6,x);top(im,1);bot(im,.5);H_(im,'first',t,T(38.5),T(41.1),960,140)
    for i,a in enumerate((T(41.2),T(42.5),T(43.1),T(43.9),T(45.2),T(46.2))): cen(im,f'tr{i}',430+(i%3)*530,420+(i//3)*170,fade(t,a,T(51.0)),pop(t,a))
    H_(im,'nat',t,T(47.4),T(50.9),960,150);H_(im,'old',t,T(51.8),T(57.1),960,180);note(im,'n_ai')
def d_k3(im,t,c):
    T=lambda x:g(6,x);S_=(92.245,11.555);label(im,'sent',c(*S_),t,T(57.3),T(73),-40,-150,False);top(im,.9);H_(im,'eyes',t,T(61.4),T(66.0),960,170);a=T(66.9);o=fade(t,a,T(73));R=ring(c,*S_,5+5.2*1)
    if o>0: m=c(*S_);k=e((t-a)/.9);Q=m+(R-m)*k;fillp(im,Q,(80,200,255),.16*o);poly(im,Q,GOLD,7,o,True);cen(im,'k5',m[0],max(R[:,1])+66,fade(t,a+.6,T(73)),pop(t,a+.6))
    src(im,'s_sen')
def d_k4(im,t,c):
    T=lambda x:g(6,x);top(im,1);H_(im,'y04',t,T(75.5),T(85.7),800,190);src(im,'s_04');note(im,'n_ex')
    for la,a,s,col,n in ((12.9,T(82.4),-1,GRN,'up'),(7.2,T(84.0),1,RED,'dn')):
        o=fade(t,a,g(6,85.7))
        if o>0:
            p=c(92.9 if la>10 else 93.8,la);k=18*math.sin(t*5)
            for dx in(-60,0,60): q=p+[dx,60+s*(60+k) if s>0 else -40+s*(60+k)];poly(im,A3([q-[0,s*70],q]),col,12,o);arrow(im,q,(0,s),o,col,1.3)
            cen(im,n,p[0],p[1]+(230 if s>0 else -215),o,pop(t,a))
def d_k5(im,t,S): T=lambda x:g(6,x);right(im,.6);top(im,.95);H_(im,'lh',t,T(85.8),T(91.2),1180,170);bot(im,.6);cen(im,'dead',1180,170,fade(t,T(91.3),g(7,.1),.6,.5));note(im,'n_ai');src(im,'s_04')
# ---------------- 9
def d_l1(im,t,c): T=lambda x:g(7,x);chap(im,'ch5',t,T(.1),T(6.3));label(im,'gal',c(93.87,6.82),t,T(5.0),T(7),300,30);label(im,'gn',c(93.72,7.1),t,T(3.9),T(7),-330,0,False)
def d_l2(im,t,S): T=lambda x:g(7,x);chap(im,'ch5',t,T(-5),T(21.4));top(im,1);H_(im,'rs',t,T(13.2),T(21.4),1000,200);bot(im,.9*fade(t,T(18.9),T(21.4)));H_(im,'j33',t,T(18.9),T(21.4),960,900);note(im,'n_ai');src(im,'s_port')
def d_l3(im,t,S):
    T=lambda x:g(7,x);A=(T(22.8),T(28.1),T(30.2),T(32.0),T(35.6));E=T(42.6);chap(im,'ch5',t,T(-5),E)
    for i,a in enumerate(A):
        b=A[i+1] if i<4 else E
        if a<=t<b or (i==4 and t>=a): cen_top(im,f'kg{i+1}',960,250,fade(t,A[0],E,.25) if i==0 else fade(t,-1,E))
    note(im,'n_ai');src(im,'s_gov')
def cen_top(im,n,cx,y,o): cc,a=sp(n);put(im,cc,a,cx-cc.shape[1]/2,y,o)
def d_l4(im,t,S):
    T=lambda x:g(7,x);A=(T(43.9),T(49.9));E=T(56.5);chap(im,'ch5',t,T(-5),E);right(im,.6)
    for i,a in enumerate(A):
        if (i==0 and a<=t<A[1]) or (i==1 and t>=a): cen_top(im,f'kc{i+1}',1370,230,fade(t,A[0],E,.25) if i==0 else fade(t,-1,E))
    note(im,'n_ai');src(im,'s_cri')
def d_l5(im,t,c): top(im,.95);H_(im,'opin',t,g(7,56.6),g(7,64.7),960,150)
def d_m1(im,t,c):
    T=lambda x:g(7,x);top(im,.8);left(im,1);H_(im,'sum_',t,T(64.9),T(88.3),620,120)
    for i,a in enumerate((T(69.3),T(71.5),T(74.9),T(77.7),T(80.6),T(84.9))): o=fade(t,a,T(88.3));lef(im,f'rc{i}',80-50*(1-e((t-a)/.3)),290+i*112,o)
    note(im,'n_sim');o=fade(t,T(85.5),T(88.3));pin(im,c(*KK),o,RED,12)
def d_m2(im,t,c): T=lambda x:g(7,x);top(im,1);H_(im,'a8b',t,T(88.8),T(92.2),960,210);H_(im,'chg',t,T(92.6),T(96),960,140);oval(im,c,fade(t,T(93),T(96)),t,GOLD,6)
def d_m3(im,t,c): top(im,1);H_(im,'cmt',t,g(7,96.2),g(7,100.4),960,170)
def d_m4(im,t,c): T=lambda x:g(7,x);top(im,1);H_(im,'next',t,T(100.8),999,960,205);a=T(107.4);cen(im,'sub',960,960,fade(t,a,999),pop(t,a)*(1+.02*math.sin(t*6)))

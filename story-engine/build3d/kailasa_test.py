import bpy, math, random, sys
import numpy as np
W,H,SPP,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(7); rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# ---------- materials
def mat(name,c1,c2,scale=0.35,bump=0.35,rough=0.9,fine=6.0,band=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=n.get('Principled BSDF'); b.inputs['Roughness'].default_value=rough
    g=n.new('ShaderNodeNewGeometry')
    t1=n.new('ShaderNodeTexNoise'); t1.inputs['Scale'].default_value=scale; t1.inputs['Detail'].default_value=8
    t2=n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=fine; t2.inputs['Detail'].default_value=5
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.70
    r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1)
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.12
    l.new(g.outputs['Position'],t1.inputs['Vector']); l.new(g.outputs['Position'],t2.inputs['Vector'])
    l.new(t1.outputs['Fac'],r.inputs['Fac'])
    if band:
        mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.03,.03,.9); t3=n.new('ShaderNodeTexNoise'); t3.inputs['Scale'].default_value=1; t3.inputs['Detail'].default_value=4
        l.new(g.outputs['Position'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],t3.inputs['Vector'])
        r2=n.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.38; r2.color_ramp.elements[1].position=.62; r2.color_ramp.elements[0].color=(.55,.52,.50,1); r2.color_ramp.elements[1].color=(1.15,1.08,1.0,1)
        l.new(t3.outputs['Fac'],r2.inputs['Fac']); mx=n.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'
        l.new(r.outputs['Color'],mx.inputs[0]); l.new(r2.outputs['Color'],mx.inputs[1]); l.new(mx.outputs[0],b.inputs['Base Color'])
    else: l.new(r.outputs['Color'],b.inputs['Base Color'])
    l.new(t2.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def flat(name,c,rough=.85):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; return m
M_rock=mat('rock',(.040,.040,.036),(.20,.17,.13),.22,1.0,fine=2.2)
M_cut=mat('cut',(.085,.082,.080),(.25,.235,.215),.30,.6,fine=3.0,band=True)
M_car=mat('carved',(.17,.16,.15),(.40,.375,.34),.45,.35,fine=6)
M_wood=mat('wood',(.10,.055,.025),(.24,.14,.07),1.5,.2)
# ---------- terrain as height field
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def vnoise(x,y,f,seed):
    r=np.random.default_rng(seed); G=r.random((256,256)); X=x*f+1000; Y=y*f+1000
    xi=np.floor(X).astype(int); yi=np.floor(Y).astype(int); fx=X-xi; fy=Y-yi
    fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); g=lambda a,b:G[a%256,b%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,f,o=5,s=1):
    a=0;k=1;t=0
    for i in range(o): a+=k*vnoise(x,y,f*2**i,s+i); t+=k;k*=.5
    return a/t
TX,TY0,TY1=25.5,-40,41      # outer trench
IX,IY0,IY1=15.5,-31,29      # island left standing
def floorz(x,y):
    lv=np.where(x<0,7.0,11.0)+np.where(y>12,3.5,0)+np.where(y>29,2.5,0)+np.where((y<-18)&(x>0),-3,0)
    return lv
def height(x,y):
    hill=33*smooth(-62,-30,y)+7*smooth(20,110,y)-10*smooth(45,120,np.abs(x))-30*smooth(150,420,y)+34*smooth(480,800,y)*vnoise(x,y,.006,5)
    h=hill+(fbm(x,y,.045,5,3)-.5)*7+(fbm(x,y,.25,4,9)-.5)*2.0
    wob=(fbm(x,y,.22,3,20)-.5)*1.6
    inT=(np.abs(x)+wob*.6<TX)&(y+wob>TY0)&(y+wob<TY1)
    inI=(np.abs(x)+wob*.5<IX)&(y+wob*.5>IY0)&(y+wob*.5<IY1)
    fl=floorz(x,y)+(fbm(x,y,.35,4,31)-.5)*1.5
    # ledges where men stand
    led=(np.abs(x)+wob*.6>TX-2.2)&(np.sin(y*.16+ (x>0)*2)>.1)
    fl=np.where(led,fl+7.5,fl)
    led2=(y+wob>TY1-2.6); fl=np.where(led2,fl+6,fl)
    h2=np.where(inT&~inI,np.minimum(h,fl),h)
    rough=13.5+(fbm(x,y,.3,4,55)-.5)*3
    h2=np.where(inI,np.minimum(h2,rough),h2)
    return h2,(inT)
def grid(x0,x1,y0,y1,st,mats,skirt=False):
    xs=np.arange(x0,x1+1e-6,st); ys=np.arange(y0,y1+1e-6,st); X,Y=np.meshgrid(xs,ys); Z,c=height(X,Y)
    v=np.stack([X,Y,Z],-1).reshape(-1,3); nx,ny=len(xs),len(ys)
    i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); f=np.stack([i,i+1,i+nx+1,i+nx],1)
    me=bpy.data.meshes.new('g'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); me.polygons.foreach_set('loop_total',np.full(len(f),4))
    cf=c.reshape(-1)[f].all(1).astype(int); 
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',cf); me.update(); me.validate()
    o=bpy.data.objects.new('g',me); sc.collection.objects.link(o); return o
grid(-34,34,-48,50,.2,[M_rock,M_cut])
def outer():
    # coarse surroundings, with the fine patch left out
    st=3.0; xs=np.arange(-420,420,st); ys=np.arange(-120,900,st); X,Y=np.meshgrid(xs,ys); Z,_=height(X,Y)
    v=np.stack([X,Y,Z],-1).reshape(-1,3); nx,ny=len(xs),len(ys)
    i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); f=np.stack([i,i+1,i+nx+1,i+nx],1)
    c=v[f].mean(1); k=~((np.abs(c[:,0])<32)&(c[:,1]>-46)&(c[:,1]<48)); f=f[k]
    me=bpy.data.meshes.new('o'); me.from_pydata(v.tolist(),[],f.tolist()); me.materials.append(M_rock); me.update()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('o',me); sc.collection.objects.link(o)
outer()
# ---------- carved stone builder
V=[];F=[]
def add(v,f):
    b=len(V); V.extend(v); F.extend([tuple(i+b for i in q) for q in f])
def frus(cx,cy,z0,z1,a0,b0,a1,b1):
    v=[(cx+sx*a0,cy+sy*b0,z0) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(cx+sx*a1,cy+sy*b1,z1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    add(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)])
def box(cx,cy,z0,z1,a,b): frus(cx,cy,z0,z1,a,b,a,b)
def lathe(cx,cy,z,prof,n=8,rot=math.pi/8):
    v=[];f=[]
    for r,h in prof: v+=[(cx+r*math.cos(rot+2*math.pi*i/n),cy+r*math.sin(rot+2*math.pi*i/n),z+h) for i in range(n)]
    for k in range(len(prof)-1):
        for i in range(n): j=(i+1)%n; f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    add(v,f)
def kuta(x,y,z,s):
    box(x,y,z,z+.9*s,.62*s,.62*s); box(x,y,z+.9*s,z+1.05*s,.80*s,.80*s)
    lathe(x,y,z+1.05*s,[(.55*s,0),(.72*s,.25*s),(.66*s,.55*s),(.38*s,.85*s),(.10*s,1.0*s),(.14*s,1.1*s),(.02*s,1.35*s)],8)
def shala(x,y,z,s,ax,L):
    a,b=(L*s,.6*s) if ax=='x' else (.6*s,L*s)
    box(x,y,z,z+.9*s,a,b); box(x,y,z+.9*s,z+1.05*s,a+.16*s,b+.16*s)
    n=9; pr=[(.72*s*math.cos(math.pi*i/(n-1)),1.05*s+.85*s*math.sin(math.pi*i/(n-1))) for i in range(n)]
    v=[]
    for e in(-1,1):
        for p,q in pr: v.append((x+e*a,y+p,z+q) if ax=='x' else (x+p,y+e*b,z+q))
    f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    add(v,f)
    for t in(-.55,0,.55):
        px,py=(x+t*a,y) if ax=='x' else (x,y+t*b)
        lathe(px,py,z+1.9*s,[(.1*s,0),(.13*s,.1*s),(.02*s,.32*s)],6)
def cornice(cx,cy,z,a,b,d,t):
    frus(cx,cy,z,z+t*.45,a+d*.55,b+d*.55,a+d,b+d); frus(cx,cy,z+t*.45,z+t,a+d,b+d,a+d*.25,b+d*.25)
def wall(cx,cy,z0,z1,a,b,pit=1.35,niche=True):
    box(cx,cy,z0,z1,a,b); h=z1-z0
    for s in(-1,1):
        for (L,o,ax) in((a,b,'x'),(b,a,'y')):
            n=max(3,int(2*L/pit)); 
            for i in range(n+1):
                t=-L+2*L*i/n; w=.16
                if ax=='x':
                    box(cx+t*.985,cy+s*(o+.10),z0,z1-.05,w,.12); box(cx+t*.985,cy+s*(o+.14),z1-.35*min(1,h/2),z1-.05,w*1.7,.18)
                else:
                    box(cx+s*(o+.10),cy+t*.985,z0,z1-.05,.12,w); box(cx+s*(o+.14),cy+t*.985,z1-.35*min(1,h/2),z1-.05,.18,w*1.7)
            if niche and h>1.6:
                for i in range(n):
                    if i%2: continue
                    t=(-L+2*L*(i+.5)/n)*.985
                    if ax=='x': box(cx+t,cy+s*(o+.16),z0+.25*h,z0+.68*h,.30,.13); frus(cx+t,cy+s*(o+.18),z0+.70*h,z0+.84*h,.42,.18,.08,.1)
                    else: box(cx+s*(o+.16),cy+t,z0+.25*h,z0+.68*h,.13,.30); frus(cx+s*(o+.18),cy+t,z0+.70*h,z0+.84*h,.18,.42,.1,.08)
def tower(cx,cy,z,w,tiers,hh,sh=.80):
    for k in range(tiers):
        h=hh*(.92**k); wall(cx,cy,z,z+h*.52,w,w,1.15); cornice(cx,cy,z+h*.52,w,w,.45,h*.16); z2=z+h*.68
        s=h*.30; nw=w*sh
        e=w-.15
        for sx in(-1,1):
            for sy in(-1,1): kuta(cx+sx*(e-.35*s),cy+sy*(e-.35*s),z2,s*1.05)
        for sd in(-1,1):
            shala(cx,cy+sd*(e-.3*s),z2,s*1.1,'x',1.5); shala(cx+sd*(e-.3*s),cy,z2,s*1.1,'y',1.5)
            for q in(-.5,.5):
                if w>4: kuta(cx+q*w*1.05,cy+sd*(e-.25*s),z2,s*.8); kuta(cx+sd*(e-.25*s),cy+q*w*1.05,z2,s*.8)
        box(cx,cy,z2,z+h,nw+.1,nw+.1); z=z+h; w=nw
    r=w*1.02
    lathe(cx,cy,z,[(r*.78,0),(r*.80,.9),(r*1.10,1.0),(r*1.16,1.6),(r*1.08,2.5),(r*.82,3.4),(r*.42,4.0),(r*.16,4.25),(r*.24,4.5),(r*.20,4.8),(r*.05,5.0),(.02,5.9)],8)
    for i in range(4):
        a=i*math.pi/2; frus(cx+math.cos(a)*r*1.05,cy+math.sin(a)*r*1.05,z+1.2,z+3.1,.55,.55,.12,.12)
    return z
VY=13
wall(0,VY,12,17.2,10.2,10.2,1.5); cornice(0,VY,17.2,10.2,10.2,.75,1.0)
tower(0,VY,18.1,8.7,3,4.1)
for sx,sy in((-1,-1),(1,-1),(-1,1),(1,1),(0,1),(-1,0),(1,0)):     # sub shrines round the tower
    x,y=sx*11.3,VY+sy*11.3
    wall(x,y,12,16.0,1.9,1.9,1.1); cornice(x,y,16,1.9,1.9,.35,.5); tower(x,y,16.5,1.6,2,1.7,.72)
# hall in front
MY=-8; wall(0,MY,12,18.0,11.2,9.0,1.5); cornice(0,MY,18,11.2,9,.8,1.0); box(0,MY,19,19.5,10.4,8.3); box(0,MY,19.5,20.0,8.6,6.6)
lathe(0,MY,20,[(5.6,0),(5.6,.25),(4.9,.35),(4.6,.6),(3.5,.7),(3.2,1.0),(1.9,1.1),(1.5,1.5),(.5,1.7),(.02,2.1)],32)
for i in range(16):
    a=2*math.pi*i/16; frus(math.cos(a)*4.9,MY+math.sin(a)*4.9,20.3,20.75,.45,.45,.12,.12)
for sx in(-1,1):
    for sy in(-1,1): kuta(sx*9.6,MY+sy*7.4,19.4,1.3)
    for t in(-.45,0,.45): shala(sx*9.7,MY+t*9,19.4,.85,'y',1.1)
for t in(-.5,0,.5): shala(t*11,MY-7.4,19.4,.9,'x',1.2)
# bull pavilion
NY=-25; wall(0,NY,12,17.6,4.6,4.4,1.4); cornice(0,NY,17.6,4.6,4.4,.6,.8); box(0,NY,18.4,19.2,4,3.8); cornice(0,NY,19.2,3.8,3.6,.3,.5)
for sx in(-1,1):
    for sy in(-1,1): kuta(sx*3.3,NY+sy*3.1,19.6,.9)
box(0,-18,12,16.4,2.0,3.2)
me=bpy.data.meshes.new('temple'); me.from_pydata(V,[],F); me.materials.append(M_car); me.update()
o=bpy.data.objects.new('temple',me); sc.collection.objects.link(o)
bv=o.modifiers.new('b','BEVEL'); bv.width=.045; bv.segments=1; bv.limit_method='ANGLE'
# unfinished skirts of raw rock against the temple
def rocks(n,fn,smin,smax,m):
    bases=[]
    for k in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); b=bpy.context.object
        for v in b.data.vertices: v.co*=.72+.5*random.random()
        b.data.materials.append(m); bases.append(b.data); bpy.data.objects.remove(b)
    for i in range(n):
        x,y=fn(); z=float(height(np.array([x]),np.array([y]))[0][0]); s=random.uniform(smin,smax)**1.0
        ob=bpy.data.objects.new('r',random.choice(bases)); ob.location=(x,y,z+s*.2); ob.scale=(s*random.uniform(.7,1.3),s,s*random.uniform(.5,.9)); ob.rotation_euler=(random.random()*3,random.random()*3,random.random()*6); sc.collection.objects.link(ob)
def trench():
    while True:
        x=random.uniform(-TX+1,TX-1); y=random.uniform(TY0+1,TY1-1)
        if not(abs(x)<IX+.3 and IY0-.3<y<IY1+.3): return x,y
rocks(1500,trench,.10,.42,M_cut); rocks(160,trench,.45,.95,M_cut)
rocks(500,lambda:(random.choice((-1,1))*random.uniform(TX+1,TX+9),random.uniform(-38,45)),.1,.6,M_rock)
rocks(2600,lambda:(random.uniform(-62,62),random.uniform(-62,110)),.08,.34,M_rock)
rocks(260,lambda:(random.uniform(-60,-TX-1),random.uniform(-50,60)),.4,1.3,M_rock)
def island(): return random.uniform(-IX+.3,IX-.3),random.uniform(IY0+.5,IY1-.5)
rocks(700,island,.15,.75,M_cut)
# ---------- people
SK=[flat('sk%d'%i,c,.6) for i,c in enumerate(((.17,.08,.04),(.24,.12,.065),(.12,.055,.03)))]
CL=[flat('cl%d'%i,c,.95) for i,c in enumerate(((.78,.72,.60),(.70,.60,.42),(.62,.30,.10),(.48,.09,.05)))]
IR=flat('iron',(.05,.05,.055),.4)
def person(pose,sk,dh,tb):
    import bmesh
    bm=bmesh.new(); mi=[]
    from mathutils import Matrix,Vector
    def cyl(a,b,r0,r1,m,n=8):
        a,b=Vector(a),Vector(b); d=b-a; L=d.length; rot=d.to_track_quat('Z','Y').to_matrix().to_4x4()
        g=bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r0,radius2=r1,depth=L,matrix=Matrix.Translation((a+b)/2)@rot)
        for v in g['verts']:
            for f in v.link_faces: f.material_index=m
    def sph(c,r,m,sz=1):
        g=bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=7,radius=r,matrix=Matrix.Translation(c)@Matrix.Diagonal((1,1,sz,1)))
        for v in g['verts']:
            for f in v.link_faces: f.material_index=m
    if pose=='hit':   # bent, hammer raised
        hip=(0,0,.86); sh=(0,.24,1.34); hd=(0,.34,1.58)
        cyl((-.15,-.10,0),(-.09,0,.5),.055,.07,0); cyl((.15,.20,0),(.09,.05,.5),.055,.07,0)
        cyl((-.02,0,.40),hip,.25,.17,1); cyl(hip,sh,.15,.19,0)
        cyl((-.18,.24,1.34),(-.16,.52,1.05),.05,.045,0); cyl((-.16,.52,1.05),(-.05,.74,.86),.045,.035,0); cyl((-.05,.70,.95),(-.03,.84,.62),.022,.018,3)
        cyl((.18,.24,1.36),(.28,.30,1.66),.05,.045,0); cyl((.28,.30,1.66),(.24,.16,1.92),.045,.035,0); cyl((.24,.36,1.94),(.24,-.10,1.96),.02,.02,3); cyl((.24,.34,1.84),(.24,.34,2.06),.06,.06,3)
    elif pose=='carry':
        hip=(0,0,.90); sh=(0,.02,1.42); hd=(0,.03,1.66)
        cyl((-.10,-.22,0),(-.08,0,.5),.055,.07,0); cyl((.10,.22,0),(.08,0,.5),.055,.07,0)
        cyl((0,0,.42),hip,.24,.16,1); cyl(hip,sh,.14,.19,0)
        for s in(-1,1): cyl((s*.19,.02,1.42),(s*.33,.06,1.66),.05,.04,0); cyl((s*.33,.06,1.66),(s*.20,.05,1.92),.04,.035,0)
        cyl((0,.03,1.84),(0,.03,2.02),.17,.30,4,12); sph((0,.03,2.04),.24,5,.55)
    else:
        hip=(0,0,.92); sh=(0,0,1.44); hd=(0,.02,1.68)
        cyl((-.10,0,0),(-.08,0,.5),.055,.07,0); cyl((.10,.04,0),(.08,0,.5),.055,.07,0)
        cyl((0,0,.30),hip,.25,.16,1); cyl(hip,sh,.15,.20,1); cyl((-.20,0,1.42),(-.30,.06,1.1),.05,.045,0); cyl((-.3,.06,1.1),(-.2,.25,1.0),.045,.035,0)
        cyl((.20,0,1.42),(.42,.28,1.5),.05,.04,0); cyl((.42,.28,1.5),(.55,.58,1.62),.04,.03,0)
    sph(hd,.125,0,1.15); sph((hd[0],hd[1]-.01,hd[2]+.10),.155,2,.62)
    me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    for m in(SK[sk],CL[dh],CL[tb],IR,M_wood,M_cut): me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    return me
P={k:[person(k,i%3,random.choice((0,0,1)),random.choice((0,1,2,3))) for i in range(5)] for k in('hit','carry','stand')}
def put(k,x,y,z,r,s=1.0):
    ob=bpy.data.objects.new('p',random.choice(P[k])); ob.location=(x,y,z); ob.rotation_euler=(0,0,r); ob.scale=(s*1.12,)*3; sc.collection.objects.link(ob)
hz=lambda x,y: float(height(np.array([x]),np.array([y]))[0][0])
def flatspot(x,y):
    a=[hz(x+dx,y+dy) for dx,dy in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5))]; return max(a)-min(a)<.5,a[0]
n=0
while n<170:
    x,y=trench(); ok,z=flatspot(x,y)
    if not ok: continue
    near=abs(x)<IX+2.5 or abs(x)>TX-3
    k='hit' if near and random.random()<.8 else random.choice(('carry','carry','stand','hit'))
    r=(math.pi/2 if x>0 else -math.pi/2) if abs(x)<IX+2.5 else (-math.pi/2 if x>0 else math.pi/2)
    put(k,x,y,z,r+random.uniform(-.5,.5)); n+=1
for i in range(34):      # men on the raw block and on the roofs
    x,y=island(); 
    if abs(x)<11.8 and (MY-9.6<y<MY+9.6 or VY-11<y<VY+11): continue
    put('hit',x,y,hz(x,y),random.random()*6.3)
for i in range(16): a=random.random()*6.28; rr=random.uniform(6.3,7.6); put(random.choice(('hit','hit','stand')),rr*math.cos(a)*1.25,MY+rr*math.sin(a)*.95,20.0 if abs(rr*math.cos(a)*1.25)<8.4 and abs(rr*math.sin(a)*.95)<6.5 else 19.5,a+math.pi/2)
for i in range(74):      # crowd on the rim
    s=random.choice((-1,-1,1)); x=s*(TX+1.3+random.random()**2*11); y=random.uniform(-32,40); put(random.choice(('carry','stand','carry')),x,y,hz(x,y),random.random()*6.3)
# ladders and bamboo platforms round the tower
LV=[];LF=[]
def bar(a,b,r):
    from mathutils import Vector
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))).normalized(); w=d.cross(u)
    i=len(LV)
    for p in(a,b):
        for k in range(6): an=k*math.pi/3; LV.append(tuple(p+u*r*math.cos(an)+w*r*math.sin(an)))
    for k in range(6): LF.append((i+k,i+(k+1)%6,i+6+(k+1)%6,i+6+k))
def ladder(x,y,z0,z1,dx,dy,w=.35):
    L=(z1-z0); ox,oy=(0,w) if dx else (w,0)
    for s in(-1,1): bar((x+s*ox,y+s*oy,z0),(x+s*ox+dx,y+s*oy+dy,z1),.06)
    for i in range(int(L/.4)): t=(i+.5)/(L/.4); bar((x-ox+dx*t,y-oy+dy*t,z0+L*t),(x+ox+dx*t,y+oy+dy*t,z0+L*t),.035)
for y in(-22,-4,9,22): ladder(-TX+3.4,y,hz(-TX+3.4,y),31,-3.0,0); ladder(TX-3.4,y+3,hz(TX-3.4,y+3),31,3.0,0)
ladder(-12.6,-12,12,19.6,1.6,0); ladder(12.6,-4,12,19.6,-1.6,0)
for sx in(-1,1):
    for z in(20.6,24.4,28.0):
        w=9.9-(z-20.6)*.33
        bar((sx*w,VY-w,z),(sx*w,VY+w,z),.07); bar((-w,VY-w,z),(w,VY-w,z),.07)
    for t in(-.8,-.4,0,.4,.8): w=9.9; bar((sx*w,VY+t*w,17.6),(sx*(w-2.6),VY+t*(w-2),29.5),.07); bar((t*w,VY-w,17.6),(t*(w-2),VY-w+2.6,29.5),.07)
me=bpy.data.meshes.new('lad'); me.from_pydata(LV,[],LF); me.materials.append(M_wood); me.update(); o=bpy.data.objects.new('lad',me); sc.collection.objects.link(o)
for z in(20.75,24.55,28.15):
    w=9.9-(z-20.6)*.33
    for q in range(5): t=random.uniform(-.85,.85); put(random.choice(('hit','hit','stand')),-w,VY+t*w,z,-math.pi/2+random.uniform(-.3,.3)); put('hit',t*w,VY-w,z,random.uniform(-.3,.3))
# ---------- trees on the hill
M_leaf=mat('leaf',(.018,.032,.010),(.070,.095,.028),1.4,.9); 
bt=[]
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); b=bpy.context.object
    for v in b.data.vertices: v.co*=.75+.45*random.random()
    b.data.materials.append(M_leaf); bt.append(b.data); bpy.data.objects.remove(b)
for i in range(900):
    x=random.uniform(-150,150); y=random.uniform(-30,300)
    if abs(x)<TX+8 and y<52: continue
    if fbm(np.array([x]),np.array([y]),.03,3,77)[0]<.47: continue
    s=random.uniform(.7,2.4); z=hz(x,y)
    for q in range(3):
        ob=bpy.data.objects.new('t',random.choice(bt)); ob.location=(x+random.uniform(-.8,.8)*s,y+random.uniform(-.8,.8)*s,z+s*random.uniform(.5,1.1)); ob.scale=(s,s,s*.75); ob.rotation_euler=(0,0,random.random()*6); sc.collection.objects.link(ob)
# ---------- light, haze, camera
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB')
e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(1.0,.60,.30,1); e[1].position=.42; e[1].color=(.10,.24,.55,1); k=e.new(.14); k.color=(.62,.58,.62,1)
nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=.40
sun=bpy.data.lights.new('s','SUN'); sun.energy=7.6; sun.angle=.012; sun.color=(1,.70,.42); so=bpy.data.objects.new('s',sun); so.rotation_euler=(math.radians(50),0,math.radians(-96)); sc.collection.objects.link(so)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,700,30)); hb=bpy.context.object; hb.scale=(900,1900,110)
hm=bpy.data.materials.new('haze'); hm.use_nodes=True; n=hm.node_tree.nodes; n.remove(n['Principled BSDF']); vs=n.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value=.0008; vs.inputs['Anisotropy'].default_value=.55; vs.inputs['Color'].default_value=(1,.86,.70,1)
hm.node_tree.links.new(vs.outputs[0],n['Material Output'].inputs['Volume']); hb.data.materials.append(hm)
from mathutils import Vector
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(-35,-60,57); tgt=Vector((1,3,19.5)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=29; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.shift_y=.07
cam.clip_end=2000
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.volume_bounces=0; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45
sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)

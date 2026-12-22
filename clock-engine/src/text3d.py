from kit import *
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import mapbox_earcut as ec,os
FD='/home/claude/insta-yt-automation/fort-engine/titles/';FC='/home/claude/jaipur/titles/package/files/'
def contours(text,font,size=1.,track=0.,n=7):
    ttf='/tmp/'+os.path.basename(font)+'.ttf'
    if not os.path.exists(ttf): f=TTFont(font);f.flavor=None;f.save(ttf)
    f=TTFont(ttf);gs=f.getGlyphSet();order=f.getGlyphOrder();upm=f['head'].unitsPerEm
    face=hb.Face(hb.Blob.from_file_path(ttf));hf=hb.Font(face);b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(hf,b)
    x=0;out=[]
    for g,p in zip(b.glyph_infos,b.glyph_positions):
        pen=DecomposingRecordingPen(gs);gs[order[g.codepoint]].draw(pen);cur=[];C=[]
        for op,a in pen.value:
            if op=='moveTo': cur=[a[0]]
            elif op=='lineTo': cur.append(a[0])
            elif op=='qCurveTo':
                pts=list(a);p0=cur[-1]
                for i in range(len(pts)-1):
                    c=pts[i];e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                    for k in range(1,n+1): t=k/n;cur.append(((1-t)**2*p0[0]+2*t*(1-t)*c[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*c[1]+t*t*e[1]))
                    p0=e
            elif op=='curveTo':
                p0=cur[-1];c1,c2,e=a
                for k in range(1,n+1): t=k/n;cur.append(tuple((1-t)**3*p0[j]+3*t*(1-t)**2*c1[j]+3*t*t*(1-t)*c2[j]+t**3*e[j] for j in(0,1)))
            elif op in('closePath','endPath'):
                if len(cur)>2:
                    q=np.array(cur,float)
                    if np.allclose(q[0],q[-1]): q=q[:-1]
                    C.append(q)
        out.append([(q+[x+p.x_offset,p.y_offset])*size/upm for q in C]);x+=p.x_advance+track*upm
    return out,(x-track*upm)*size/upm
def area(q): return .5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
def letters(text,font,size,depth,mat=GOLD,side=None,track=0.,bev=.012):
    """each glyph an extruded, bevelled mesh lying in xy plane, face up (+z)"""
    from matplotlib.path import Path as MP
    G,w=contours(text,font,size,track);ms=[];side=mat if side is None else side;bv=bev*size
    for C in G:
        m=M()
        if C:
            A=[area(q) for q in C];sg=np.sign(A[int(np.argmax(np.abs(A)))]);outs=[q for q,a in zip(C,A) if a*sg>0];hol=[q for q,a in zip(C,A) if a*sg<0]
            for o in outs:
                H=[h for h in hol if MP(o).contains_point(h[0]) or MP(o).contains_point(h.mean(0))]
                rings=[]
                for k,q in enumerate([o]+H):
                    q=q[::-1] if (area(q)>0)!=(k==0) else q   # outer ccw, holes cw
                    d=np.roll(q,-1,0)-q;l=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;d/=l;n=np.stack([d[:,1],-d[:,0]],1);vn=n+np.roll(n,1,0);vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),.35);inn=q-vn*bv;rings.append(inn)
                    f=lambda p,z:np.column_stack([p,np.full(len(p),z)]);q1=np.roll(q,-1,0);i1=np.roll(inn,-1,0)
                    m.quads(np.stack([f(q,0),f(q1,0),f(q1,depth-bv),f(q,depth-bv)],1),np.column_stack([n,0*n[:,0]]),side);bn=np.column_stack([n*.7,0*n[:,0]+.7]);m.quads(np.stack([f(q,depth-bv),f(q1,depth-bv),f(i1,depth),f(inn,depth)],1),bn,mat)
                v=np.concatenate(rings);t=ec.triangulate_float64(v,np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1,3)
                if len(t): m.tris(np.column_stack([v,np.full(len(v),depth)])[t],[0,0,1],mat)
        ms.append(m if m.P else None)
    return ms,w

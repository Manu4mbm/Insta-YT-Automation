W,H=1080,1350
base=1075; unit=4.6; bw=168; ry=24
items=[("Diesel",128,"s"),("Petrol",117,"s"),("Bitumen",62,"d"),("Cooking gas",39,"d")]
xs=[118,345,572,799]
T,TL,C,INK,SL="#0F766E","#5EB5AC","#F97362","#111827","#64748B"
o=[]
a=o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, DejaVu Sans, Arial, sans-serif">')
a('<defs><filter id="s" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="8" stdDeviation="14" flood-color="#111827" flood-opacity="0.09"/></filter></defs>')
a(f'<rect width="{W}" height="{H}" fill="#F7F8FA"/>')
a(f'<text x="60" y="122" font-size="66" font-weight="800" fill="{INK}" letter-spacing="-1.5">Too much diesel.</text>')
a(f'<text x="60" y="200" font-size="66" font-weight="800" fill="{INK}" letter-spacing="-1.5">Too little cooking gas.</text>')
a(f'<text x="60" y="262" font-size="34" fill="{SL}">What India made for every 100 tonnes it used, FY 2025-26</text>')
a(f'<rect x="44" y="300" width="992" height="930" rx="30" fill="#fff" filter="url(#s)"/>')
def cyl(x,top,bot,fill,cap,stroke=None,dash=False):
    if dash:
        a(f'<path d="M{x},{top} V{bot} M{x+bw},{top} V{bot}" stroke="{SL}" stroke-width="3" stroke-dasharray="9 9" fill="none" opacity=".65"/>')
        a(f'<ellipse cx="{x+bw/2}" cy="{top}" rx="{bw/2}" ry="{ry}" fill="none" stroke="{SL}" stroke-width="3" stroke-dasharray="9 9" opacity=".65"/>')
        return
    a(f'<path d="M{x},{top} V{bot} A{bw/2},{ry} 0 0 0 {x+bw},{bot} V{top} Z" fill="{fill}"/>')
    a(f'<ellipse cx="{x+bw/2}" cy="{top}" rx="{bw/2}" ry="{ry}" fill="{cap}"/>')
line=base-100*unit
for (n,v,k),x in zip(items,xs):
    top=base-v*unit; cx=x+bw/2
    if k=="s":
        cyl(x,top,base,T,"#2A9187")
        num=T; ty=top-ry-18
    else:
        cyl(x,line,top,None,None,dash=True)
        cyl(x,top,base,C,"#FBA095")
        num="#C2412D"; ty=top-ry-18
    a(f'<text x="{cx}" y="{ty}" font-size="80" font-weight="800" text-anchor="middle" fill="{num}">{v}</text>')
    a(f'<text x="{cx}" y="{base+76}" font-size="{34 if n=="Cooking gas" else 36}" font-weight="700" text-anchor="middle" fill="{INK}">{n}</text>')
    if n=="Cooking gas": a(f'<text x="{cx}" y="{base+114}" font-size="30" text-anchor="middle" fill="{SL}">(LPG)</text>')
# demand line
a(f'<line x1="76" x2="1004" y1="{line}" y2="{line}" stroke="{INK}" stroke-width="4"/>')
a(f'<text x="1002" y="{line-52}" font-size="32" font-weight="700" text-anchor="end" fill="{INK}">100 = what India used</text>')
a(f'<text x="60" y="1284" font-size="24" fill="{SL}">Source: PPAC, Snapshot of India’s Oil and Gas Data, November 2026.</text>')
a(f'<text x="60" y="1316" font-size="24" fill="{SL}">Production divided by consumption. Petrol use includes blended ethanol.</text>')
a('</svg>')
open('g.html','w').write('<!DOCTYPE html><meta charset="utf-8"><style>body{margin:0}svg{display:block}</style>'+"\n".join(o))

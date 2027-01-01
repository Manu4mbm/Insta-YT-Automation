import pyproj,json
g=json.load(open('S/geo.json'));PS=pyproj.Proj(proj='laea',lat_0=g['lat'],lon_0=g['lon'],ellps='WGS84');U=g['R']*1e5
pa=lambda lo,la:tuple(v/U for v in PS(lo,la))

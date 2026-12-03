"""Read-only measurements and geometric reach previews from authorized player data."""
from .grid_profiles import center,measure
from .spatial import point
from .tactical_scene import number
from math import dist

def preview(v,a):
    p=point(a['origin']);known={tuple(c['at']):c['z'] for c in v['cells']}
    if p not in known:raise ValueError('origine ignota')
    radius=number(a['radius_m'],0,1000);z=known[p];origin=(*center(v['grid'],p),z/1000)
    out=[list(q) for q,h in known.items() if dist(origin,(*center(v['grid'],q),h/1000))<=radius+1e-9]
    return {'cells':sorted(out),'radius_m':radius,'basis':'distanza dai centri di celle note; non portata RAW, non LOS, non bersagli'}

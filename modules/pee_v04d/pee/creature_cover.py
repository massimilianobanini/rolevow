"""Master-only line-of-effect samples incl. interposed creature prisms.
Fractions are not categorical cover, nor exhaustive proof of targetability.
"""
from .effect_propagation import rays
from .ray_geometry import clip,poly,EPS
from .grid_profiles import center
from .tactical_movement import footprint

def sample(s,attacker,target,channel='projectiles',*,include_creatures=True):
    if attacker==target:raise ValueError('attore identico')
    a,b=s['actors'][attacker],s['actors'][target];g=s['grid'];r=rays(s,channel)
    origin=r.xyz(a['at'],a['z']+a['eye']);targets=[]
    for q in sorted(footprint(b,tuple(b['at']))):
        x,y=center(g,q);pg=poly(g,q)
        # Centre plus near-vertices, at three heights; geometry evidence only.
        xy=[(x,y)]+[(x+(X-x)*.7,y+(Y-y)*.7) for X,Y in pg]
        for X,Y in xy:
            for f in (.2,.5,.8):targets.append((X,Y,(b['z']+b['height']*f)/1000))
    bodies=[]
    if include_creatures:
        for i,v in sorted(s['actors'].items()):
            if i in (attacker,target):continue
            for q in footprint(v,tuple(v['at'])):bodies.append((i,poly(g,q),v['z']/1000,(v['z']+v['height'])/1000))
    blocked=terrain=creatures=0;interposed=set()
    for p in targets:
        wall=not r.clear(origin,p);hits=set()
        for i,pg,lo,hi in bodies:
            t=clip(origin,p,pg,lo,hi)
            if t and t[1]>EPS and t[0]<1-EPS and t[1]-t[0]>EPS:hits.add(i)
        terrain+=wall;creatures+=bool(hits);blocked+=bool(wall or hits);interposed.update(hits)
    return {'samples':len(targets),'clear':len(targets)-blocked,'blocked':blocked,'terrain_blocked_samples':terrain,'creature_blocked_samples':creatures,'interposed':sorted(interposed),'fraction_blocked':blocked/len(targets),'basis':'solo Master; campionamento geometrico, non classe di copertura RAW; non sommare categorie'}

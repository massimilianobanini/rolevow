"""Master-only geometric cover sampling; no conversion to RAW cover categories.
Separate projectiles from visibility: use declared projectile blocking or solid fallback.
"""
from copy import deepcopy
from .ray_geometry import Rays
from .tactical_movement import footprint
from .grid_profiles import center

def sample(s,attacker,target):
    if attacker==target:raise ValueError('bersaglio identico')
    a,b=s['actors'][attacker],s['actors'][target];world=deepcopy(s)
    for v in world['walls'].values():v['opaque']=v.get('projectiles',v['blocks'])
    for v in world['volumes'].values():v['opaque']=v.get('projectiles',v['blocks'])
    r=Rays(world);origin=r.xyz(a['at'],a['z']+a['eye']);points=[]
    for q in sorted(footprint(b,tuple(b['at']))):
        x,y=center(s['grid'],q)
        for frac in (.2,.5,.8):points.append((x,y,(b['z']+b['height']*frac)/1000))
    clear=sum(r.clear(origin,p) for p in points)
    return {'samples':len(points),'clear':clear,'blocked':len(points)-clear,'fraction_blocked':(len(points)-clear)/len(points),'basis':'campioni geometrici Master-only; non categoria di copertura RAW, non attacco; altre creature non incluse'}

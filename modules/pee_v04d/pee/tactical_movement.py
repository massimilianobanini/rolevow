"""Geometry-only footprint placement and movement, no roll or automatic action."""
from .grid_profiles import neighbors,cost
from .spatial import point
from .positions import key
from heapq import heappush,heappop

def footprint(actor,p):return {(p[0]+x,p[1]+y,p[2]) for x,y in actor['footprint']}
def overlap(a,b,c,d):return max(a,c)<min(b,d)
def valid(s,actor,p,z,ignore=None,mode=None):
    cells=footprint(actor,p)
    for q in cells:
        v=s['cells'].get(key(q))
        if v is None or (mode=='walk' and (not v['surface'] or v['z']!=z)):return False
        if any(c['surface'] and tuple(c['at'][:2])==q[:2] and z<c['z']<z+actor['height'] for c in s['cells'].values()):return False
        if any(v['blocks'] and q[:2] in {tuple(c[:2]) for c in v['cells']} and overlap(z,z+actor['height'],v['low'],v['high']) for v in s['volumes'].values()):return False
    for i,b in s['actors'].items():
        if i!=ignore and {q[:2] for q in cells}&{q[:2] for q in footprint(b,tuple(b['at']))} and overlap(z,z+actor['height'],b['z'],b['z']+b['height']):return False
    for u in cells:
        for v in cells:
            if blocked(s,u,v,z,actor['height']):return False
    return True

def blocked(s,p,q,z,h):
    return any(not v['open'] and v['blocks'] and {tuple(v['a']),tuple(v['b'])}=={p,q} and overlap(z,z+h,v['low'],v['high']) for v in s['walls'].values())

def step(s,i,p,q,z,Z,mode,parity=0):
    a=s['actors'][i];g=s['grid'];h=a['height'];p,q=point(p),point(q)
    if mode not in ('walk','fly','climb','jump','fall'):raise ValueError('modalità movimento')
    if mode not in a['modes']:raise ValueError('modalità non disponibile')
    if not valid(s,a,q,Z,i,mode):raise ValueError('destinazione non praticabile')
    if mode!='walk' or p[2]!=q[2] or z!=Z:
        # Non-walk traversal requires an explicit directed link and adjudication.
        links=[v for v in s['links'].values() if (tuple(v['a']),v['z1'],tuple(v['b']),v['z2'],v['mode'])==(p,z,q,Z,mode)]
        if not links:raise ValueError('collegamento non autorizzato')
        # Links are Master-adjudicated trajectories; reject a straight crossing through a known blocking volume in square scenes.
        if s['grid']['kind']=='square':
            from .vision3d import movement_clear
            if not movement_clear(s,a,p,q,z,Z):raise ValueError('traiettoria bloccata')
        return links[0]['cost'],parity
    c,parity=cost(g,p,q,parity)
    dx,dy=q[0]-p[0],q[1]-p[1]
    for u in footprint(a,p):
        v=(u[0]+dx,u[1]+dy,u[2]);
        if blocked(s,u,v,z,h):raise ValueError('barriera')
        if g['kind']=='square' and dx and dy:
            # Conservative corner policy: both orthogonal intermediate placements and edges clear.
            for w in ((u[0]+dx,u[1],u[2]),(u[0],u[1]+dy,u[2])):
                origin=(p[0]+w[0]-u[0],p[1]+w[1]-u[1],p[2])
                if not valid(s,a,origin,z,i,'walk') or blocked(s,u,w,z,h) or blocked(s,w,v,z,h):raise ValueError('angolo bloccato')
    return c*max(s['cells'][key(u)]['cost'] for u in footprint(a,q)),parity

"""Master-only candidate propagation. Sampled rays are evidence, not RAW cover categories."""
from copy import deepcopy
from collections import deque
from .ray_geometry import Rays
from .grid_profiles import center,neighbors
from .positions import key

def rays(s,channel):
    if channel not in ('vision','projectiles','solid','effect'):raise ValueError('canale')
    world=deepcopy(s)
    for kind in ('walls','volumes'):
        for v in world[kind].values():
            v['opaque']=v['opaque'] if channel=='vision' else v.get('projectiles',v['blocks']) if channel=='projectiles' else v['blocks'] if channel=='solid' else v.get('effect_blocking',v['blocks'])
    return Rays(world)

def direct(s,origin,samples,channel='effect',prepared=None):
    r=prepared or rays(s,channel)
    if not samples:return 'uncertain'
    # Rays originating precisely on a surface need a separately adjudicated launch point.
    a=tuple(origin)
    if any(r.clear(a,p) for p in samples):return 'sample_clear'
    return 'sample_blocked_or_unmodelled'

def around(s,start,candidates,*,max_steps,channel='effect'):
    # Discrete declared propagation through neighbouring cells only; no automatic RAW.
    if type(max_steps) is not int or not 0<=max_steps<=1000:raise ValueError('passi propagazione')
    allowed={tuple(p) for p in candidates};start=tuple(start)
    if start not in allowed:raise ValueError('origine non ammessa')
    r=rays(s,channel);g={**s['grid'],'diagonal':'orthogonal'};todo=deque([(start,0)]);seen={start}
    def xyz(q):return (*center(g,q),(s['cells'][key(q)]['z']+100)/1000)
    while todo:
        p,d=todo.popleft()
        if d>=max_steps:continue
        for q in neighbors(g,p):
            if q not in allowed or q in seen or key(q) not in s['cells']:continue
            if r.clear(xyz(p),xyz(q)):seen.add(q);todo.append((q,d+1))
    return sorted(seen)

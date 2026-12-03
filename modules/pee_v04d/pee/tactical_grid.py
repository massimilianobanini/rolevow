"""Shortest known path in grid cells; no assumptions about GDR action economy."""
from collections import deque
from .spatial import point,edge,occupancy,known

def query(s,name,a):
    g=s['groups'][a['group']];start=tuple(s['rooms'][g['room']]['slot']);target=point(a['target']);ids=known(s,a['group']);occ=occupancy(s)
    if occ.get(target) not in ids:return None
    allow_vertical=a.get('vertical',False)
    if type(allow_vertical) is not bool:raise ValueError('verticale')
    dirs=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]+([(0,0,1),(0,0,-1)] if allow_vertical else [])
    doors=set(g['known_doors']);observed={d: (g['door_observations'].get(d,True) or g.get('closed_observations',{}).get(d,False)) for d in doors}
    q=deque([start]);prev={start:None}
    while q:
        p=q.popleft()
        if p==target:
            route=[]
            while p is not None:route.append(list(p));p=prev[p]
            return {'steps':len(route)-1,'cells':route[::-1],'basis':'last_observed'}
        for d in dirs:
            n=tuple(x+y for x,y in zip(p,d))
            if n not in prev and occ.get(n) in ids and edge(s,p,n,vertical=allow_vertical,allowed_doors=doors,observations=observed,occ=occ):prev[n]=p;q.append(n)
    return None

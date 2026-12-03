"""Known-state routing; no discovery, no movement, no RAW distance assumptions."""
from heapq import heappush,heappop
from .spatial import point,occupancy,edge,known
from .positions import eye,key

def query(s,name,a):
    g=a['group'];sg=s['groups'][g];start=eye(s,g);target=point(a['target']);ids=known(s,g);occ=occupancy(s)
    if occ.get(target) not in ids:return None
    vertical=a.get('vertical',False)
    if type(vertical) is not bool:raise ValueError('verticale')
    doors=set(sg['known_doors']);f=s.get('features',{});p=s.get('player',{})
    # Only current-room door observations may use actual state; elsewhere use memory.
    observations={d: sg['door_observations'].get(d,True) or sg.get('closed_observations',{}).get(d,False) for d in doors}
    for d in doors:
        v=s['doors'][d]
        if sg['room'] in (v['a'],v['b']):observations[d]=v['locked'] or d in f.get('closed',[])
    terrain=p.get('terrain_seen',{}).get(g,{})
    dirs=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]+([(0,0,1),(0,0,-1)] if vertical else [])
    todo=[(0,start)];dist={start:0};prev={start:None}
    while todo:
        cost,at=heappop(todo)
        if cost!=dist[at]:continue
        if at==target:
            path=[]
            while at is not None:path.append(list(at));at=prev[at]
            return {'cells':path[::-1],'steps':len(path)-1,'cost':cost,'basis':'last_observed','unit':'costo astratto, non RAW'}
        for d in dirs:
            nxt=tuple(x+y for x,y in zip(at,d));t=terrain.get(key(nxt),{})
            if occ.get(nxt) not in ids or t.get('blocked') or not edge(s,at,nxt,vertical=vertical,allowed_doors=doors,observations=observations,occ=occ):continue
            v=cost+t.get('cost',1)
            if v<dist.get(nxt,float('inf')):dist[nxt]=v;prev[nxt]=at;heappush(todo,(v,nxt))
    return None

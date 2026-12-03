"""Read-only estimate from authorized memory, not authoritative movement."""
from heapq import heappush,heappop
from .grid_profiles import neighbors,cost
from .spatial import point

def route(v,a):
    start=tuple(v['actors'][-1]['at']);goal=point(a['to']);cells={tuple(x['at']):x for x in v['cells']};g=v['grid']
    if start not in cells or goal not in cells:return None
    if len(cells)>2500:raise ValueError('limite percorso')
    walls={frozenset((tuple(w['a']),tuple(x+y for x,y in zip(w['a'],w['direction'])))) for w in v['walls'] if not w['open']}
    # Volumes may be transparent/walkable in the real world: do not infer permission from their appearance.
    occupied={tuple(c) for x in v['volumes'] for c in x['cells']};
    pq=[(0,start,0)];best={(start,0):0};previous={};end=None
    def edge(p,q):return q in cells and cells[q]['surface'] and cells[p]['z']==cells[q]['z'] and q not in occupied and frozenset((p,q)) not in walls
    while pq:
        d,p,t=heappop(pq);k=(p,t)
        if d!=best[k]:continue
        if p==goal:end=k;break
        for q in neighbors(g,p):
            if not edge(p,q):continue
            if g['kind']=='square' and p[0]!=q[0] and p[1]!=q[1]:
                sides=((q[0],p[1],p[2]),(p[0],q[1],p[2]))
                if not all(edge(p,x) and edge(x,q) for x in sides):continue
            c,T=cost(g,p,q,t);D=d+c*cells[q]['cost'];new=(q,T)
            if D<best.get(new,float('inf')):best[new]=D;previous[new]=k;heappush(pq,(D,q,T))
    if end is None:return None
    path=[];k=end
    while True:
        path.append(list(k[0]))
        if k not in previous:break
        k=previous[k]
    return {'path':path[::-1],'estimated_cost_cells':best[end],'basis':'memoria autorizzata, percorso indicativo per una cella; non autorizza movimento, ignora ostacoli non osservati e quota variabile'}

"""Independent physical and rule-grid distance facts. Does not grant combat bonuses."""
from math import hypot, sqrt, cos, radians
from .geometry_math import EPS, segment_distance, segments_intersect, polygon_margin
from .ray_geometry import poly,clip
from .grid_profiles import center
from .tactical_movement import footprint

def poly_distance(a,b):
    if polygon_margin(a[0],b)>=-EPS or polygon_margin(b[0],a)>=-EPS:return 0.
    if any(segments_intersect(p,q,r,t) for p,q in zip(a,a[1:]+a[:1]) for r,t in zip(b,b[1:]+b[:1])):return 0.
    return min(min(segment_distance(p,r,t) for p in a for r,t in zip(b,b[1:]+b[:1])),min(segment_distance(p,r,t) for p in b for r,t in zip(a,a[1:]+a[:1])))

def actors(s,i,j):
    if i==j:raise ValueError('attore identico')
    return s['actors'][i],s['actors'][j]

def distance(g,a,b,metric='grid_equal'):
    """Grid range from closest occupied cell centres with explicit metric and vertical delta.
    Physical gap is between occupied prisms, not equivalent to grid reach.
    """
    scale=float(g['size_m']);dz=abs(a['z']-b['z'])/1000;zgap=max(0.,max(a['z'],b['z'])-min(a['z']+a['height'],b['z']+b['height']))/1000
    af=footprint(a,tuple(a['at']));bf=footprint(b,tuple(b['at']));h=[];gap=[];d=[];adjacent=False
    for p in af:
        for q in bf:
            x,y=center(g,p);X,Y=center(g,q);horizontal=hypot(X-x,Y-y);h.append(horizontal)
            if g['kind']=='square':
                dx,dy=abs(p[0]-q[0]),abs(p[1]-q[1]);n=max(dx,dy);adjacent|=(n==1)
                if metric=='grid_equal':value=max(n*scale,dz)
                elif metric=='grid_orthogonal':value=(dx+dy)*scale+dz
                elif metric=='grid_alternating':
                    # Pure range from a fresh parity; not a path movement budget.
                    mn=min(dx,dy);value=(max(dx,dy)+mn//2)*scale+dz
                elif metric=='euclidean_centers':value=hypot(horizontal,dz)
                elif metric=='physical_gap':value=0
                else:raise ValueError('metrica quadrata')
            else:
                dx,dy=p[0]-q[0],p[1]-q[1];n=max(abs(dx),abs(dy),abs(dx+dy));adjacent|=(n==1)
                if metric=='hex':value=max(n*scale,dz)
                elif metric=='euclidean_centers':value=hypot(horizontal,dz)
                elif metric=='physical_gap':value=0
                else:raise ValueError('metrica esagonale')
            d.append(value);gap.append(poly_distance(poly(g,p),poly(g,q)))
    physical=hypot(min(gap),zgap)
    return {'distance_m':physical if metric=='physical_gap' else min(d),'metric':metric,'horizontal_centers_m':min(h),'vertical_feet_m':dz,'physical_gap_m':physical,'contact':physical<=EPS,'adjacent':bool(adjacent and zgap<=EPS),'vertical_gap_m':zgap,'basis':'ingombri a prismi; contatto geometrico distinto da portata RAW'}

def default_metric(g):return 'grid_equal' if g['kind']=='square' else 'hex'

def relation(s,i,j,reach_m,metric=None,channel='solid'):
    from .geometry_math import num
    from .effect_propagation import rays
    a,b=actors(s,i,j);metric=metric or default_metric(s['grid']);reach=num(reach_m,0,10000);r=distance(s['grid'],a,b,metric)
    # Multiple occupied cell centres, multiple heights. Ray clearance is advisory.
    ray=rays(s,channel);paths=[]
    for p in sorted(footprint(a,tuple(a['at']))):
        for q in sorted(footprint(b,tuple(b['at']))):
            aa=ray.xyz(p,a['z']+a['eye']);bb=ray.xyz(q,b['z']+b['height']/2)
            if ray.clear(aa,bb):paths.append((p,q));break
        if paths:break
    r.update(reach_m=reach,in_reach=r['distance_m']<=reach+EPS,clear_sample=bool(paths));return r

def flank(s,first,second,target,reach_a,reach_b,metric=None):
    if len({first,second,target})!=3:raise ValueError('tre attori distinti')
    a,b,t=[s['actors'][i] for i in (first,second,target)];g=s['grid'];metric=metric or default_metric(g)
    ra=relation(s,first,target,reach_a,metric);rb=relation(s,second,target,reach_b,metric)
    opposites=False
    # Segment must traverse the interior of a target prism; corner grazing is not proof.
    for p in sorted(footprint(a,tuple(a['at']))):
        for q in sorted(footprint(b,tuple(b['at']))):
            A=(*center(g,p),(a['z']+a['height']/2)/1000);B=(*center(g,q),(b['z']+b['height']/2)/1000)
            for v in footprint(t,tuple(t['at'])):
                pg=poly(g,v);r=clip(A,B,pg,t['z']/1000,(t['z']+t['height'])/1000)
                if r and r[1]-r[0]>EPS and r[0]>EPS and r[1]<1-EPS:
                    m=(r[0]+r[1])/2;point=tuple(x+(y-x)*m for x,y in zip(A,B))
                    if polygon_margin(point[:2],pg)>EPS:opposites=True;break
            if opposites:break
        if opposites:break
    return {'opposite_sides_sample':opposites,'both_in_reach':ra['in_reach'] and rb['in_reach'],'both_clear_sample':ra['clear_sample'] and rb['clear_sample'],'candidate':opposites and ra['in_reach'] and rb['in_reach'] and ra['clear_sample'] and rb['clear_sample'],'basis':'solo geometria; alleanza, capacità, regola opzionale e vantaggio da adapter'}

def facing(s,i,j,heading_deg,arc_deg=90):
    from .geometry_math import num
    a,b=actors(s,i,j);x,y=center(s['grid'],a['at']);X,Y=center(s['grid'],b['at']);d=hypot(X-x,Y-y);h=radians(num(heading_deg,-360,360));arc=num(arc_deg,0,360)
    if d<EPS:return 'undetermined'
    v=((X-x)*cos(h)+(Y-y)*cos(h-1.5707963267948966))/d
    return 'front' if v>=cos(radians(arc/2))-EPS else 'rear' if v<=-cos(radians(arc/2))+EPS else 'side'

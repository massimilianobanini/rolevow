"""Square-grid 2.5D ray/volume visibility. No inference of hidden objects."""
from math import dist
from .grid_profiles import center

def segment_box(a,b,lo,hi):
    t0,t1=0.,1.
    for x,y,l,h in zip(a,b,lo,hi):
        d=y-x
        if abs(d)<1e-12:
            if x<l or x>h:return False
        else:
            u,v=sorted(((l-x)/d,(h-x)/d));t0=max(t0,u);t1=min(t1,v)
            if t0>t1:return False
    return t1>1e-8 and t0<1-1e-8

def xyz(s,p,z):return (*center(s['grid'],p),z/1000)

def clear(s,a,b):
    if s['grid']['kind']!='square':raise ValueError('LOS automatica esagonale non validata')
    if not inside_domain(s,a,b):return False
    h=float(s['grid']['size_m'])/2
    for v in s['volumes'].values():
        if not v['opaque']:continue
        for p in v['cells']:
            x,y=center(s['grid'],p)
            if segment_box(a,b,(x-h,y-h,v['low']/1000),(x+h,y+h,v['high']/1000)):return False
    for v in s['walls'].values():
        if not v['opaque'] or v['open']:continue
        p,q=v['a'],v['b'];x,y=center(s['grid'],p);X,Y=center(s['grid'],q);cx,cy=(x+X)/2,(y+Y)/2
        hx=0 if x!=X else h;hy=0 if y!=Y else h
        if segment_box(a,b,(cx-hx,cy-hy,v['low']/1000),(cx+hx,cy+hy,v['high']/1000)):return False
    # Floor surfaces occlude across levels; holes are represented by absence of surface.
    for v in s['cells'].values():
        if not v['surface']:continue
        x,y=center(s['grid'],v['at']);z=v['z']/1000
        if segment_box(a,b,(x-h,y-h,z),(x+h,y+h,z)):return False
    return True

def lit(s,b):
    if s['ambient']:return True
    return any(dist(xyz(s,v['at'],v['z']),b)<=v['radius'] and clear(s,xyz(s,v['at'],v['z']),b) for v in s['lights'].values())

def visible(s,observer,target):
    a=xyz(s,observer['at'],observer['z']+observer['eye']);b=target
    d=dist(a,b)
    return d<=observer['range'] and clear(s,a,b) and (d<=observer['darkvision'] or lit(s,b))


def movement_clear(s,actor,p,q,z,Z):
    # Conservative swept box: expand obstruction by half cell and actor height.
    # Intended for straight Master-adjudicated links; curved routes require intermediate links.
    h=float(s['grid']['size_m'])/2;body=actor['height']/1000;eps=1e-7
    for dx,dy in actor['footprint']:
        a=xyz(s,(p[0]+dx,p[1]+dy,p[2]),z);b=xyz(s,(q[0]+dx,q[1]+dy,q[2]),Z)
        if not inside_domain(s,a,b):return False
        for v in s['volumes'].values():
            if not v['blocks']:continue
            for c in v['cells']:
                x,y=center(s['grid'],c)
                if segment_box(a,b,(x-2*h+eps,y-2*h+eps,v['low']/1000-body+eps),(x+2*h-eps,y+2*h-eps,v['high']/1000-eps)):return False
        for v in s['walls'].values():
            if v['open'] or not v['blocks']:continue
            x,y=center(s['grid'],v['a']);X,Y=center(s['grid'],v['b']);cx,cy=(x+X)/2,(y+Y)/2;hx=h if x!=X else 2*h;hy=h if y!=Y else 2*h
            if segment_box(a,b,(cx-hx+eps,cy-hy+eps,v['low']/1000-body+eps),(cx+hx-eps,cy+hy-eps,v['high']/1000-eps)):return False
        for v in s['cells'].values():
            if not v['surface']:continue
            x,y=center(s['grid'],v['at']);H=v['z']/1000
            # Contact with destination/source floor is allowed, intersection with body is not.
            if segment_box(a,b,(x-2*h+eps,y-2*h+eps,H-body+eps),(x+2*h-eps,y+2*h-eps,H-eps)):return False
    return True

def inside_domain(s,a,b):
    """Grid traversal: unmodelled space is not transparent. Air needs explicit cells."""
    from math import floor,ceil
    size=float(s['grid']['size_m']);p=(a[0]/size,a[1]/size);q=(b[0]/size,b[1]/size);cuts={0.,1.}
    for x,y in zip(p,q):
        if abs(x-y)<1e-12:continue
        for i in range(floor(min(x,y)-.5),ceil(max(x,y)+.5)):
            t=(i+.5-x)/(y-x)
            if 0<t<1:cuts.add(t)
    cs=sorted(cuts);domain={tuple(v['at'][:2]) for v in s['cells'].values()}
    for t,u in zip(cs,cs[1:]):
        m=(t+u)/2;xy=tuple(floor(x+(y-x)*m+.5) for x,y in zip(p,q))
        if xy not in domain:return False
    return True

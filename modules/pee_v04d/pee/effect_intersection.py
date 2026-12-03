"""Certified lower/upper bounds via triangle-prism subdivision. No exact claim at a boundary."""
from math import dist
from .effect_shapes import EPS
from .ray_geometry import poly
from .tactical_movement import footprint

def triangle_area(t):
    a,b,c=t;return abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2

def classify(shape,polygon,lo,hi,depth=7):
    if lo>hi:raise ValueError('quota')
    if type(depth) is not int or not 0<=depth<=10:raise ValueError('precisione')
    # A planar effect intersects a footprint only if the plane passes through the volume.
    if shape.plane is not None:
        if not lo-EPS<=shape.plane<=hi+EPS:return {'lower':0.,'upper':0.,'center':False,'witness':False,'status':'outside','samples':[]}
        lo=hi=shape.plane
    area_mode=hi-lo<EPS
    slab=shape.slab()
    if slab is not None and (hi<slab[0]-EPS or lo>slab[1]+EPS):return {'lower':0.,'upper':0.,'center':False,'witness':False,'status':'outside','samples':[]}
    base=(sum(p[0] for p in polygon)/len(polygon),sum(p[1] for p in polygon)/len(polygon),(lo+hi)/2)
    witness=False;samples=[]
    def visit(t,z,Z,n):
        nonlocal witness
        weight=triangle_area(t)*(1 if area_mode else Z-z)
        p=(sum(v[0] for v in t)/3,sum(v[1] for v in t)/3,(z+Z)/2)
        rad=max(dist(p,(*v,h)) for v in t for h in (z,Z));m=shape.margin(p,slice_z=area_mode)
        if m>EPS:
            witness=True
            if len(samples)<24:samples.append(p)
        if m>=rad+EPS:return weight,weight
        if m < -rad-EPS:return 0.,0.
        if n==0:return 0.,weight
        edges=[(dist(t[i],t[(i+1)%3]),i) for i in range(3)];length,i=max(edges)
        if not area_mode and Z-z>length:
            mid=(z+Z)/2;a,b=visit(t,z,mid,n-1),visit(t,mid,Z,n-1)
        else:
            u,v,w=t[i],t[(i+1)%3],t[(i+2)%3];mid=((u[0]+v[0])/2,(u[1]+v[1])/2)
            a,b=visit((u,mid,w),z,Z,n-1),visit((mid,v,w),z,Z,n-1)
        return a[0]+b[0],a[1]+b[1]
    total=lower=upper=0.
    for i in range(1,len(polygon)-1):
        t=(polygon[0],polygon[i],polygon[i+1]);total+=triangle_area(t)*(1 if area_mode else hi-lo);a,b=visit(t,lo,hi,depth);lower+=a;upper+=b
    lower=max(0.,min(1.,lower/total));upper=max(lower,min(1.,upper/total))
    if shape.margin(base,slice_z=area_mode)>EPS:witness=True;samples.insert(0,base)
    return {'lower':lower,'upper':upper,'center':shape.contains(base),'witness':witness,'status':'outside' if upper==0 else 'inside' if lower>=1-EPS else 'intersects' if witness or lower>0 else 'uncertain','samples':samples}

def decision(r,policy):
    if policy=='center':return 'included' if r['center'] else 'excluded'
    if policy=='intersection':return 'included' if r['witness'] or r['lower']>0 else 'excluded' if r['upper']==0 else 'uncertain'
    if policy=='half':return 'included' if r['lower']>=.5 else 'excluded' if r['upper']<.5 else 'uncertain'
    if policy=='full':return 'included' if r['lower']>=1-EPS else 'excluded' if r['upper']<1-EPS else 'uncertain'
    raise ValueError('criterio di inclusione')

def actor_result(g,actor,shape,policy='intersection',depth=7):
    z=actor['z']/1000;Z=z+actor['height']/1000
    rs=[classify(shape,poly(g,q),z,Z,depth) for q in sorted(footprint(actor,tuple(actor['at'])))];n=len(rs)
    result={'lower':sum(r['lower'] for r in rs)/n,'upper':sum(r['upper'] for r in rs)/n,'center':any(r['center'] for r in rs),'witness':any(r['witness'] for r in rs),'samples':[p for r in rs for p in r['samples']][:96]}
    result['inclusion']=decision(result,policy);return result

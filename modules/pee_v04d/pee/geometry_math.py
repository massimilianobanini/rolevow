"""Shared lightweight Euclidean geometry; no spell definitions."""
from math import sqrt,isfinite

EPS=1e-8

def num(x,lo=-1000000,hi=1000000):
    if type(x) not in (int,float) or not isfinite(x) or not lo<=x<=hi:raise ValueError('numero non valido')
    return float(x)
def vector(x,n=3):
    if not isinstance(x,(list,tuple)) or len(x)!=n:raise ValueError('coordinate')
    return tuple(num(v) for v in x)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def norm(a):return sqrt(dot(a,a))
def unit(a):
    a=vector(a);d=norm(a)
    if d<EPS:raise ValueError('direzione nulla')
    return tuple(x/d for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def segment_distance(p,a,b):
    d=sub(b,a);n=dot(d,d)
    if n<EPS:return norm(sub(p,a))
    t=max(0,min(1,dot(sub(p,a),d)/n));return norm(sub(p,tuple(x+t*y for x,y in zip(a,d))))
def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def segments_intersect(a,b,c,d):
    if max(min(a[0],b[0]),min(c[0],d[0]))>min(max(a[0],b[0]),max(c[0],d[0]))+EPS or max(min(a[1],b[1]),min(c[1],d[1]))>min(max(a[1],b[1]),max(c[1],d[1]))+EPS:return False
    return orient(a,b,c)*orient(a,b,d)<=EPS and orient(c,d,a)*orient(c,d,b)<=EPS
def polygon(vertices):
    if not isinstance(vertices,(list,tuple)) or not 3<=len(vertices)<=64:raise ValueError('poligono')
    p=[vector(v,2) for v in vertices]
    if len(set(p))!=len(p) or abs(sum(x*Y-X*y for (x,y),(X,Y) in zip(p,p[1:]+p[:1])))<EPS:raise ValueError('poligono degenere')
    for i,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
        for j,(c,d) in enumerate(zip(p,p[1:]+p[:1])):
            if j<=i or j in ((i-1)%len(p),(i+1)%len(p)):continue
            if segments_intersect(a,b,c,d):raise ValueError('poligono autointersecante')
    return p

def polygon_margin(p,vertices):
    # Signed distance, positive inside; boundary is zero. Works for simple concave polygons.
    x,y=p;inside=False;distance=float('inf')
    for a,b in zip(vertices,vertices[1:]+vertices[:1]):
        distance=min(distance,segment_distance(p,a,b))
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return distance if inside else -distance


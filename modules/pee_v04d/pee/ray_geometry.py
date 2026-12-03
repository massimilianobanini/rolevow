"""Convex square/hex prism and edge ray tests, independent of rulesets."""
from math import cos,sin,pi,sqrt
from .grid_profiles import center
EPS=1e-8

def poly(g,p):
    x,y=center(g,p);s=float(g['size_m'])
    if g['kind']=='square':
        h=s/2;return [(x-h,y-h),(x+h,y-h),(x+h,y+h),(x-h,y+h)]
    r=s/sqrt(3);theta=pi/6 if g['kind']=='hex_pointy' else 0
    return [(x+r*cos(theta+j*pi/3),y+r*sin(theta+j*pi/3)) for j in range(6)]

def clip(a,b,polygon,lo=None,hi=None):
    """Closed interval along segment inside convex CCW polygon and optional z slab."""
    left,right=0.,1.;dx=b[0]-a[0];dy=b[1]-a[1]
    constraints=[]
    for (x,y),(X,Y) in zip(polygon,polygon[1:]+polygon[:1]):
        ux,uy=X-x,Y-y
        constraints.append((ux*(a[1]-y)-uy*(a[0]-x),ux*dy-uy*dx))
    if lo is not None:constraints.extend(((a[2]-lo,b[2]-a[2]),(hi-a[2],a[2]-b[2])))
    for c,d in constraints:
        if abs(d)<EPS:
            if c < -EPS:return None
        elif d>0:left=max(left,-c/d)
        else:right=min(right,-c/d)
        if left>right+EPS:return None
    return left,right

def edge_hit(a,b,p,q,lo,hi):
    # p/q are endpoints of the finite wall segment in xy.
    ux,uy=q[0]-p[0],q[1]-p[1];dx,dy=b[0]-a[0],b[1]-a[1]
    cross=dx*uy-dy*ux;wx,wy=p[0]-a[0],p[1]-a[1]
    if abs(cross)<EPS:
        if abs(wx*uy-wy*ux)>EPS:return False
        # Ray collinear with a wall: conservatively block any interior intersection.
        from .vision3d import segment_box
        return segment_box(a,b,(min(p[0],q[0])-EPS,min(p[1],q[1])-EPS,lo),(max(p[0],q[0])+EPS,max(p[1],q[1])+EPS,hi))
    t=(wx*uy-wy*ux)/cross;u=(wx*dy-wy*dx)/cross
    z=a[2]+t*(b[2]-a[2]);return EPS<t<1-EPS and -EPS<=u<=1+EPS and lo-EPS<=z<=hi+EPS

class Rays:
    def __init__(self,s):
        self.g=s['grid'];self.polys={tuple(c['at']):poly(self.g,c['at']) for c in s['cells'].values()}
        self.domain=list({p[:2]:v for p,v in self.polys.items()}.values())
        self.domain_boxes=[(p,self.bounds(p)) for p in self.domain]
        self.slabs=[(self.polys[tuple(c['at'])],c['z']/1000,c['z']/1000) for c in s['cells'].values() if c['surface']]
        for v in s['volumes'].values():
            if v['opaque']:
                self.slabs.extend((self.polys[tuple(q)],v['low']/1000,v['high']/1000) for q in v['cells'])
        self.slab_boxes=[(p,lo,hi,self.bounds(p)) for p,lo,hi in self.slabs]
        self.walls=[]
        for v in s['walls'].values():
            if v['open'] or not v['opaque']:continue
            x,y=center(self.g,v['a']);X,Y=center(self.g,v['b']);dx,dy=X-x,Y-y;n=(dx*dx+dy*dy)**.5
            half=float(self.g['size_m'])/(2 if self.g['kind']=='square' else 2*sqrt(3));cx,cy=(x+X)/2,(y+Y)/2;ux,uy=-dy/n*half,dx/n*half
            self.walls.append(((cx-ux,cy-uy),(cx+ux,cy+uy),v['low']/1000,v['high']/1000))
    @staticmethod
    def bounds(p):
        return min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)
    @staticmethod
    def intersects(b,c):
        return not (b[2]<c[0]-EPS or c[2]<b[0]-EPS or b[3]<c[1]-EPS or c[3]<b[1]-EPS)
    def xyz(self,p,z):return (*center(self.g,p),z/1000)
    def clear(self,a,b):
        box=(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
        intervals=sorted(t for p,bounds in self.domain_boxes if self.intersects(box,bounds) and (t:=clip(a,b,p)) is not None)
        end=0.
        for lo,hi in intervals:
            if lo>end+EPS:return False
            end=max(end,hi)
            if end>=1-EPS:break
        if end<1-EPS:return False
        zlo,zhi=sorted((a[2],b[2]))
        for p,lo,hi,bounds in self.slab_boxes:
            if hi<zlo-EPS or lo>zhi+EPS or not self.intersects(box,bounds):continue
            t=clip(a,b,p,lo,hi)
            if t and t[1]>EPS and t[0]<1-EPS:return False
        return not any(edge_hit(a,b,*w) for w in self.walls)

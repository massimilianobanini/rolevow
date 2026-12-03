"""Original parametric geometry in metres. Pure geometry; no spell definitions or rules."""
from math import hypot, sqrt, cos, sin, radians, isfinite, pi

from .geometry_math import EPS,num,vector,dot,sub,norm,unit,cross,polygon,polygon_margin

class Shape:
    """Margin is 1-Lipschitz. Positive interior, zero boundary, negative exterior.
    Planar forms have an independent height, zero denotes an explicit plane.
    Origin is centre/base/start as documented; no implicit cell-size scaling.
    """
    kinds={'circle','square','rectangle','ring','polygon','sphere','hemisphere','cube','box','cylinder','cone','line','wall'}
    def __init__(self,spec):
        if not isinstance(spec,dict):raise ValueError('forma')
        k=spec.get('shape');self.kind=k
        if k not in self.kinds:raise ValueError('forma sconosciuta')
        self.origin=vector(spec['origin_m']);self.plane=None
        keys={'shape','origin_m'}
        def get(name,lo=EPS,hi=10000,default=None):
            keys.add(name);return num(spec[name] if name in spec else default,lo,hi)
        if k in ('circle','ring','sphere','hemisphere','cylinder'):
            self.r=get('radius_m')
            if k=='ring':self.inner=get('inner_radius_m',0,self.r-EPS)
        if k in ('circle','ring','polygon','square','rectangle','cylinder','wall'):
            self.h=get('height_m',0 if k not in ('cylinder','wall') else EPS,10000,0 if k not in ('cylinder','wall') else None)
            if self.h==0:self.plane=self.origin[2]
        if k in ('square','cube'):
            self.l=self.w=get('side_m')
            if k=='cube':self.h=self.l
        if k in ('rectangle','box','wall'):
            self.l=get('length_m');self.w=get('width_m')
            if k=='box':self.h=get('height_m')
        if k in ('square','rectangle','cube','box','wall','polygon'):
            self.rotation=radians(get('rotation_deg',-360,360,0));self.anchor=spec.get('anchor','center' if k in ('cube','box') else 'base_center');keys.add('anchor')
            if self.anchor not in ('center','base_center','base_corner'):raise ValueError('ancoraggio')
            if self.plane is not None and self.anchor=='center':pass
            if k=='polygon':
                if self.anchor=='base_corner':raise ValueError('ancoraggio poligono')
                self.vertices=polygon(spec['vertices_m']);keys.add('vertices_m')
        if k in ('line','cone','hemisphere'):
            self.d=unit(spec.get('direction',[1,0,0] if k!='hemisphere' else [0,0,1]));keys.add('direction')
            # Stable rectangular cross-section orientation including vertical lines.
            ref=(0,0,1) if abs(self.d[2])<.999 else (0,1,0)
            self.u=unit(cross(ref,self.d));self.v=cross(self.d,self.u)
            if k!='hemisphere':self.l=get('length_m')
            if k=='cone':self.angle=radians(get('angle_deg',.001,179.999)/2)
            if k=='line':self.w=get('width_m');self.h=get('height_m')
        if set(spec)-keys:raise ValueError('parametri non pertinenti: '+','.join(sorted(set(spec)-keys)))
        self.spec=dict(spec)
    def margin(self,p,*,slice_z=False):
        x,y,z=sub(p,self.origin);k=self.kind
        if k=='sphere':return self.r-hypot(x,y,z)
        if k=='hemisphere':return min(self.r-hypot(x,y,z),dot((x,y,z),self.d))
        if k in ('cone','line'):
            d=dot((x,y,z),self.d);u=dot((x,y,z),self.u);v=dot((x,y,z),self.v)
            return min(d,self.l-d,d*sin(self.angle)-hypot(u,v)*cos(self.angle)) if k=='cone' else min(d,self.l-d,self.w/2-abs(u),self.h/2-abs(v))
        if k in ('circle','cylinder','ring'):
            r=hypot(x,y);xy=self.r-r
            if k=='ring':xy=min(xy,r-self.inner)
            return (xy if slice_z and -EPS<=z<=self.h+EPS else min(xy,z,self.h-z)) if self.h else xy
        c,s=cos(self.rotation),sin(self.rotation);u,v=x*c+y*s,-x*s+y*c
        if k=='polygon':xy=polygon_margin((u,v),self.vertices)
        elif self.anchor=='base_corner':xy=min(u,self.l-u,v,self.w-v)
        else:xy=min(self.l/2-abs(u),self.w/2-abs(v))
        if not self.h:return xy
        vertical=self.h/2-abs(z) if self.anchor=='center' else min(z,self.h-z)
        return xy if slice_z and vertical>=-EPS else min(xy,vertical)
    def slab(self):
        if self.kind in ('circle','cylinder','ring','polygon','square','rectangle','cube','box','wall'):
            z=self.origin[2];h=self.h
            return (z-h/2,z+h/2) if getattr(self,'anchor','base_center')=='center' else (z,z+h)
        return None
    def contains(self,p):
        return (self.plane is None or abs(p[2]-self.plane)<=EPS) and self.margin(p)>=-EPS

"""Optional square/axial-hex geometry. Physical distances and game costs separate."""
from decimal import Decimal, DecimalException
from math import sqrt,hypot
from .spatial import point

def scale_m(value,unit):
    if unit not in ('m','ft') or type(value) not in (str,int,float):raise ValueError('scala')
    try:d=Decimal(str(value))*(Decimal('0.3048') if unit=='ft' else Decimal(1))
    except (DecimalException,ValueError,OverflowError):raise ValueError('scala non valida') from None
    if not d.is_finite() or not Decimal('.001')<=d<=1000:raise ValueError('scala')
    return d

def grid(kind='square',size=5,unit='ft',diagonal='orthogonal'):
    if kind not in ('square','hex_pointy','hex_flat'):raise ValueError('griglia')
    if diagonal not in ('orthogonal','equal','alternating','euclidean'):raise ValueError('diagonale')
    if kind!='square' and diagonal!='orthogonal':raise ValueError('profilo esagonale')
    return {'kind':kind,'size_m':str(scale_m(size,unit)),'unit':unit,'size':str(size),'diagonal':diagonal}

def center(g,p):
    x,y,z=point(p);s=float(g['size_m']);k=g['kind']
    if k=='square':return (x*s,y*s)
    # size is center-to-center distance of adjacent hexes, not edge length.
    if k=='hex_pointy':return (s*(x+y/2),s*sqrt(3)/2*y)
    return (s*sqrt(3)/2*x,s*(y+x/2))

def neighbors(g,p):
    x,y,z=point(p)
    ds=[(1,0),(-1,0),(0,1),(0,-1)]
    if g['kind']!='square':ds += [(1,-1),(-1,1)]
    elif g['diagonal']!='orthogonal':ds += [(1,1),(1,-1),(-1,1),(-1,-1)]
    return [(x+dx,y+dy,z) for dx,dy in ds]

def cost(g,p,q,parity=0):
    if q not in neighbors(g,p):raise ValueError('passo')
    diag=g['kind']=='square' and p[0]!=q[0] and p[1]!=q[1]
    if not diag:return 1,parity
    if g['diagonal']=='alternating':return 1+parity,1-parity
    if g['diagonal']=='euclidean':return sqrt(2),parity
    return 1,parity

def measure(g,p,q,z1=0,z2=0):
    a,b=center(g,p),center(g,q);h=hypot(a[0]-b[0],a[1]-b[1]);dz=(z2-z1)/1000
    return {'horizontal_m':round(h,6),'rise_m':dz,'straight_m':round(hypot(h,dz),6),'straight_ft':round(hypot(h,dz)/.3048,6)}

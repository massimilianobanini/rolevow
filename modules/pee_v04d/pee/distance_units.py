"""Pure, opt-in metric measurements; square grid only; not movement cost."""
from decimal import Decimal, localcontext
from .spatial import point,occupancy
from .positions import key

def measure(s,a):
    g=a['group'];p,q=point(a['from']),point(a['to']);occ=occupancy(s);rooms=set(s['groups'][g]['known_rooms'])
    if occ.get(p) not in rooms or occ.get(q) not in rooms:return None
    known=s.get('altimetry',{}).get('surface_seen',{}).get(g,{})
    if key(p) not in known or key(q) not in known:return None
    scale=s.get('player',{}).get('scale',{})
    if scale.get('unit') not in ('m','ft'):return None
    with localcontext() as ctx:
        ctx.prec=32
        unit=Decimal(str(scale['units_per_cell']))*(Decimal('0.3048') if scale['unit']=='ft' else Decimal(1))
        xy=(Decimal((p[0]-q[0])**2+(p[1]-q[1])**2)).sqrt()*unit
        dz=Decimal(known[key(q)]['height_mm']-known[key(p)]['height_mm'])/1000
        dist=(xy**2+dz**2).sqrt()
        fmt=lambda n: str(n.quantize(Decimal('.001')))
        return {'horizontal_m':fmt(xy),'rise_m':fmt(dz),'straight_m':fmt(dist),'straight_ft':fmt(dist/Decimal('0.3048')),'basis':'geometria euclidea fra quote osservate; non distanza percorribile né costo RAW; arrotondamento solo in uscita'}

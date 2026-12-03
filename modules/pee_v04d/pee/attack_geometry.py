"""Master-only attack geometry: range bands, physical contact, projectile cover and access.
Never decides hit, advantage, damage or ability costs."""
from .geometry_math import num
from .combat_geometry import relation
from .creature_cover import sample

def preview(s,a):
    i,j=a['attacker'],a['target'];kind=a.get('kind','melee');maximum=num(a['max_m'],0,10000);minimum=num(a.get('min_m',0),0,maximum);normal=num(a.get('normal_m',maximum),minimum,maximum)
    if kind not in ('melee','ranged','spell'):raise ValueError('tipo attacco')
    channel=a.get('channel','solid' if kind=='melee' else 'projectiles')
    r=relation(s,i,j,maximum,a.get('metric'),channel);d=r['distance_m'];r['range_band']='too_close' if d<minimum-1e-8 else 'out_of_range' if d>maximum+1e-8 else 'long' if d>normal+1e-8 else 'normal';r['kind']=kind
    if kind!='melee':r['cover_samples']=sample(s,i,j,channel)
    r['basis']='solo Master; accessibilità, condizioni, gittata, copertura e danno da adapter';return r

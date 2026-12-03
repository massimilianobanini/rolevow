"""Discrete visibility/illumination model, not optical physics."""
from .spatial import point,occupancy,features,known

def mutate(s,op,a):
    lights=features(s).setdefault('lights',{});i=a['id']
    if not isinstance(i,str) or not i:raise ValueError('ID luce')
    if op=='light_remove':
        if i not in lights:raise ValueError('luce sconosciuta')
        del lights[i];return {'id':i,'removed':True}
    p=point(a['at']);r=a['radius'];power=a.get('power',1)
    if p not in occupancy(s) or type(r) is not int or not 0<=r<=128 or type(power) is not int or not 1<=power<=100:raise ValueError('luce')
    lights[i]={'at':list(p),'radius':r,'power':power};return {'id':i}

def query(s,name,a):
    from .line_of_sight import ray
    ids=known(s,a['group']);g=s['groups'][a['group']];occ=occupancy(s);q=point(a['target']);eye=tuple(s['rooms'][g['room']]['slot'])
    if occ.get(q) not in ids or not ray(s,eye,q,allowed=ids,allowed_doors=set(g['known_doors'])):return None
    total=0
    for light in s.get('features',{}).get('lights',{}).values():
        p=tuple(light['at']);r=light['radius'];d=abs(p[0]-q[0])+abs(p[1]-q[1])
        if occ.get(p) in ids and p[2]==q[2] and d<=r and ray(s,p,q,allowed=ids,allowed_doors=set(g['known_doors'])):total+=light['power']*(r+1-d)//(r+1)
    return total

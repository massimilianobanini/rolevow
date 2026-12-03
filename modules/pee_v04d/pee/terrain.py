"""Terrain is authored; observations are separate. No automatic RAW cover/cost."""
from copy import deepcopy
from .positions import layer,authorized,key,eye
from .spatial import point,occupancy
from .markers import text

def mutate(s,op,a):
    authorized(a);p=layer(s);q=point(a['at']);occ=occupancy(s);r=occ.get(q)
    if r is None:raise ValueError('cella inesistente')
    k=key(q);world=p.setdefault('terrain',{})
    if op=='terrain_set':
        b=a.get('blocked',False);cost=a.get('cost',1)
        if type(b) is not bool or type(cost) is not int or not 1<=cost<=100:raise ValueError('terreno')
        if b and (any(eye(s,g)==q for g in s['groups']) or any(tuple(v['at'])==q for v in p.get('actors',{}).values())):raise ValueError('cella occupata')
        world[k]={'at':list(q),'blocked':b,'cost':cost,'label':text(a.get('label','terreno'))};return {'at':list(q)}
    g=a['group']
    if s['groups'][g]['room']!=r:raise ValueError('terreno non osservabile')
    seen=p.setdefault('terrain_seen',{}).setdefault(g,{})
    seen[k]=deepcopy(world.get(k,{'at':list(q),'blocked':False,'cost':1,'label':'libero'}));return {'at':list(q)}

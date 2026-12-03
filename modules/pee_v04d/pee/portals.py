"""Multiple distinct apertures between existing rooms; contact alone is not a door."""
from .positions import authorized,portals
from .spatial import point,footprint,adjacent,features

def mutate(s,op,a):
    authorized(a);r,t=a['a'],a['b'];p,q=point(a['from']),point(a['to']);locked=a.get('locked',False);secret=a.get('secret',False)
    if r==t or p[2]!=q[2] or p not in footprint(s,r) or q not in footprint(s,t) or not adjacent(p,q) or type(locked) is not bool or type(secret) is not bool:raise ValueError('apertura non valida')
    if any(set(portals(s,did))=={p,q} for did in s['doors']):raise ValueError('apertura duplicata')
    did=f'D{len(s["doors"])}';s['doors'][did]={'a':r,'b':t,'locked':locked,'secret':secret};features(s).setdefault('portals',{})[did]=[list(p),list(q)];return {'door':did}

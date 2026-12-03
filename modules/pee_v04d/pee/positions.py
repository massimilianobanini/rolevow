"""Exact group position, explicit movement, scale metadata; no RAW action economy."""
from .spatial import point,occupancy,edge,footprint

def layer(s):return s.setdefault('player',{})
def authorized(a):
    if a.get('authorized') is not True:raise ValueError('azione non autorizzata')
def eye(s,g):return point(s.get('player',{}).get('positions',{}).get(g,s['rooms'][s['groups'][g]['room']]['slot']))
def blocked(s,p):return s.get('player',{}).get('terrain',{}).get(key(p),{}).get('blocked',False)
def key(p):return ','.join(map(str,p))
def portals(s,did):
    d=s['doors'][did];return tuple(map(tuple,s.get('features',{}).get('portals',{}).get(did,[s['rooms'][d['a']]['slot'],s['rooms'][d['b']]['slot']])))
def check_cross(s,a):
    g=a['group'];did=a['door'];d=s['doors'][did];p,q=portals(s,did)
    if s['groups'][g]['room']==d['b']:p,q=q,p
    if eye(s,g)!=p:raise ValueError('raggiungi la porta prima di attraversarla')
    if blocked(s,q):raise ValueError('cella di arrivo bloccata')
def after_cross(s,a):
    g=a['group'];d=s['doors'][a['door']];p,q=portals(s,a['door']);dest=p if s['groups'][g]['room']==d['a'] else q
    layer(s)['positions'][g]=list(dest);layer(s).setdefault('trails',{}).setdefault(g,[]).append(list(dest))
def after_split(s,a):
    p=layer(s);p['positions'][a['group']]=list(eye(s,a['parent']));p.setdefault('trails',{})[a['group']]=[list(eye(s,a['parent']))]
def mutate(s,op,a):
    authorized(a);p=layer(s)
    if op=='scale_set':
        if 'scale' in p:raise ValueError('scala già fissata')
        n=a['units_per_cell'];u=a['unit']
        if type(n) not in (int,float) or not 0<n<=10000 or u not in ('m','ft','celle'):raise ValueError('scala')
        p['scale']={'units_per_cell':n,'unit':u};return dict(p['scale'])
    g=a['group'];room=s['groups'][g]['room'];positions=p.setdefault('positions',{});trail=p.setdefault('trails',{}).setdefault(g,[])
    if op=='position':
        if g in positions:raise ValueError('posizione già attiva: usa walk')
        q=point(a.get('at',s['rooms'][room]['slot']))
        if q not in footprint(s,room) or blocked(s,q):raise ValueError('posizione iniziale non valida')
        positions[g]=list(q);trail.append(list(q));return {'at':list(q)}
    if g not in positions:raise ValueError('attiva position')
    raw=a['cells'];at=eye(s,g);occ=occupancy(s)
    if not isinstance(raw,list) or not 1<=len(raw)<=512:raise ValueError('percorso 1..512')
    for cell in raw:
        q=point(cell)
        if occ.get(q)!=room or blocked(s,q) or not edge(s,at,q,occ=occ):raise ValueError('percorso non valido; usa move per porte')
        at=q;trail.append(list(at))
    positions[g]=list(at);return {'at':list(at),'steps':len(raw)}

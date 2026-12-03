"""Master-only consistency audit, no hidden repairs."""
from .spatial import occupancy,footprint,adjacent
from .positions import portals,eye,blocked

def check(s):
    errors=[];warnings=[]
    try:occ=occupancy(s)
    except ValueError as e:return {'errors':[str(e)],'warnings':[]}
    f=s.get('features',{});p=s.get('player',{});pairs=set()
    for did,d in s['doors'].items():
        a,b=d['a'],d['b']
        if a not in s['rooms'] or b not in s['rooms'] or a==b:errors.append('estremi '+did);continue
        x,y=portals(s,did);pair=frozenset((x,y))
        if pair in pairs:errors.append('apertura duplicata '+did)
        pairs.add(pair)
        if x not in footprint(s,a) or y not in footprint(s,b) or not adjacent(x,y):errors.append('apertura '+did)
        if (x[2]!=y[2]) != (did in f.get('stairs',[])):errors.append('verticalità '+did)
    for g,sg in s['groups'].items():
        if occ.get(eye(s,g))!=sg['room'] or blocked(s,eye(s,g)):errors.append('posizione '+g)
    positions=set()
    for i,v in p.get('actors',{}).items():
        q=tuple(v['at']);group=v['group']
        if q not in occ or q in positions or blocked(s,q) or (group is not None and (group not in s['groups'] or occ.get(q) not in s['groups'][group]['known_rooms'])):errors.append('attore non valido '+i)
        positions.add(q)
    for field in ('markers','terrain'):
        for i,v in p.get(field,{}).items():
            if tuple(v['at']) not in occ:errors.append('overlay orfano '+i)
    for g,obs in p.get('observations',{}).items():
        if g not in s['groups']:errors.append('gruppo osservazioni '+g)
        elif any(occ.get(tuple(v['at'])) not in s['groups'][g]['known_rooms'] for v in obs.values()):errors.append('osservazione fuori mappa '+g)
    if f.get('stairs') and not p.get('scale'):warnings.append('scala fisica non definita')
    return {'errors':errors,'warnings':warnings}
def query(s,name,a):
    if a.get('master') is not True:raise ValueError('solo Master')
    return check(s)

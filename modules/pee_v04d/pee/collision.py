from .spatial import point,features,occupancy,footprint,adjacent,new_room,new_door

def validate(s):
    occupancy(s)
    for did,d in s['doors'].items():
        p,q=map(tuple,s.get('features',{}).get('portals',{}).get(did,[s['rooms'][d['a']]['slot'],s['rooms'][d['b']]['slot']]))
        if p not in footprint(s,d['a']) or q not in footprint(s,d['b']) or not adjacent(p,q):raise ValueError('portale non valido')

def mutate(s,op,a):
    if op=='place':
        p=point(a['slot']);source=a['room'];q=point(a.get('from',s['rooms'][source]['slot']))
        if p[2]!=q[2]:raise ValueError('usa stairs')
        r=new_room(s,p,a.get('kind','stanza'));d=new_door(s,source,r,q,p,a.get('locked',False),a.get('secret',False));return {'room':r,'door':d}
    r=a['room'];anchor=tuple(s['rooms'][r]['slot']); raw=a['cells']
    if not isinstance(raw,list) or not 1<=len(raw)<=256:raise ValueError('celle 1..256')
    cells={point(x) for x in raw}
    if len(cells)!=len(raw) or anchor not in cells or any(c[2]!=anchor[2] for c in cells):raise ValueError('forma')
    seen={anchor};todo=[anchor]
    while todo:
        p=todo.pop()
        for c in cells-seen:
            if adjacent(p,c):seen.add(c);todo.append(c)
    if seen!=cells:raise ValueError('forma disconnessa')
    # Shapes are committed before discovery; no hidden retcon of visited geometry.
    if any(r in g['known_rooms'] for g in s['groups'].values()):raise ValueError('stanza già conosciuta')
    features(s).setdefault('shapes',{})[r]=[list(x) for x in sorted(cells)]
    validate(s);return {'room':r,'cells':len(cells)}

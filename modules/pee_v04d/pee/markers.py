"""Map objects and notes. Separate truth and explicit group observations."""
from copy import deepcopy
from .positions import layer,authorized
from .spatial import point,occupancy
KINDS={'ally','enemy','object','hazard','cover','objective','landmark','trap','loot'}
def text(v,limit=80):
    if not isinstance(v,str) or not v.strip() or len(v)>limit or any(ord(c)<32 for c in v):raise ValueError('testo')
    return v.strip()
def after_split(s,a):
    p=layer(s)
    for name in ('observations','notes','terrain_seen','actor_seen'):
        data=p.get(name,{})
        if a['parent'] in data:data[a['group']]=deepcopy(data[a['parent']])
def mutate(s,op,a):
    authorized(a);p=layer(s);i=text(a['id']);occ=occupancy(s)
    if op.startswith('note_'):
        g=a['group'];sg=s['groups'][g];notes=p.setdefault('notes',{}).setdefault(g,{})
        if op=='note_remove':
            if i not in notes:raise ValueError('nota sconosciuta')
            del notes[i];return {'id':i}
        q=point(a['at'])
        if occ.get(q) not in sg['known_rooms']:raise ValueError('area sconosciuta')
        notes[i]={'at':list(q),'label':text(a['label'],160)};return {'id':i}
    world=p.setdefault('markers',{})
    if op=='marker_set':
        q=point(a['at']);kind=a['kind']
        if q not in occ or kind not in KINDS:raise ValueError('marker')
        world[i]={'at':list(q),'kind':kind,'label':text(a['label'])};return {'id':i}
    if op=='marker_remove':
        if i not in world:raise ValueError('marker sconosciuto')
        del world[i];return {'id':i}
    g=a['group'];sg=s['groups'][g];seen=p.setdefault('observations',{}).setdefault(g,{})
    # Absence observed at the last known position; never automatically remove unseen objects.
    if a.get('absent') is True:
        if i not in seen or occ.get(tuple(seen[i]['at']))!=sg['room']:raise ValueError('assenza non osservabile')
        if i in world and world[i]['at']==seen[i]['at']:raise ValueError('oggetto ancora presente')
        del seen[i];return {'id':i,'absent':True}
    if i not in world or occ.get(tuple(world[i]['at']))!=sg['room']:raise ValueError('marker non osservabile nella stanza')
    # Caller adjudicates LOS/light/stealth; no autonomous reveal.
    seen[i]=deepcopy(world[i]);return {'id':i}

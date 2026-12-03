"""Optional individual tokens on the grid, no HP/initiative or GDR rule decisions."""
from copy import deepcopy
from .positions import layer,authorized,blocked,eye
from .spatial import point,occupancy,edge
from .markers import text

def occupied(s,p,exclude=None):
    return any(i!=exclude and tuple(v['at'])==p for i,v in s.get('player',{}).get('actors',{}).items())

def mutate(s,op,a):
    authorized(a);p=layer(s);world=p.setdefault('actors',{});i=text(a['id']);occ=occupancy(s)
    if op=='actor_place':
        q=point(a['at']);group=a.get('group');kind=a.get('kind','ally')
        if i in world or q not in occ or blocked(s,q) or occupied(s,q) or kind not in ('ally','enemy','neutral'):raise ValueError('attore o posizione non valida')
        if group is not None and (group not in s['groups'] or occ[q] not in s['groups'][group]['known_rooms']):raise ValueError('gruppo non valido')
        world[i]={'at':list(q),'group':group,'kind':kind,'label':text(a['label']),'status':text(a.get('status','presente'))};return {'id':i}
    if op=='actor_observe':
        group=a['group'];sg=s['groups'][group];seen=p.setdefault('actor_seen',{}).setdefault(group,{})
        if a.get('absent') is True:
            if i not in seen or occ.get(tuple(seen[i]['at']))!=sg['room']:raise ValueError('assenza non osservabile')
            if i in world and world[i]['at']==seen[i]['at']:raise ValueError('attore ancora presente')
            del seen[i];return {'id':i,'absent':True}
        if i not in world or occ.get(tuple(world[i]['at']))!=sg['room']:raise ValueError('attore non osservabile nella stanza')
        seen[i]={k:deepcopy(v) for k,v in world[i].items() if k!='group'};return {'id':i}
    v=world[i];group=v['group']
    # A caller cannot move or transfer an actor owned by a different group by accident.
    if a.get('group')!=group:raise ValueError('autorità del segnalino')
    if op=='actor_remove':del world[i];return {'id':i}
    if op=='actor_status':v['status']=text(a['status']);return {'id':i}
    if op=='actor_transfer':
        dst=a['target_group'];r=occ[tuple(v['at'])]
        if group is None or group==dst or dst not in s['groups'] or s['groups'][group]['room']!=r or s['groups'][dst]['room']!=r:raise ValueError('trasferimento richiede presenza dei gruppi')
        v['group']=dst;return {'id':i,'group':dst}
    raw=a['cells'];at=tuple(v['at']);vertical=a.get('vertical',False)
    if not isinstance(raw,list) or not 1<=len(raw)<=512 or type(vertical) is not bool:raise ValueError('percorso')
    sg=s['groups'][group] if group is not None else None
    for cell in raw:
        q=point(cell)
        if q not in occ or blocked(s,q) or occupied(s,q,i) or (sg is not None and occ[q] not in sg['known_rooms']):raise ValueError('cella non attraversabile')
        if not edge(s,at,q,vertical=vertical,allowed_doors=set(sg['known_doors']) if sg else None,occ=occ):raise ValueError('passaggio non valido')
        at=q
    v['at']=list(at);return {'id':i,'at':list(at),'steps':len(raw)}

def project(s,group,floor):
    p=s.get('player',{});world=p.get('actors',{});out=[]
    for i,v in p.get('actor_seen',{}).get(group,{}).items():
        if i in world and world[i]['group']==group:continue
        if v['at'][2]==floor:out.append({**deepcopy(v),'memory':True,'owned':False})
    for v in world.values():
        if v['group']==group and v['at'][2]==floor:out.append({**{k:deepcopy(x) for k,x in v.items() if k!='group'},'memory':False,'owned':True})
    return out

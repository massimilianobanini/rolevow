"""Optional authored 2.5D features; master truth versus explicitly observed snapshots."""
from copy import deepcopy
from .positions import authorized,portals
from .spatial import point,occupancy
from .markers import text
from .elevation import mm,label
from .feature_catalog import KINDS,SECRET
from .legacy import seed_for
from random import Random
import re

def data(s):return s.setdefault('environment_v4',{})
def volume(v):return v['low_mm'],v['high_mm']
def intersects(a,b):
    # Logical floors do not prevent physical intersection at the same XY.
    return bool({(x,y) for x,y,z in a['cells']} & {(x,y) for x,y,z in b['cells']}) and max(a['low_mm'],b['low_mm'])<min(a['high_mm'],b['high_mm'])
def conflicts(a,b):
    # Solid + fluid may legitimately coexist (submerged columns); two solids cannot overlap.
    return a['role']==b['role']=='solid' and intersects(a,b)
def check_feature(s,v,i):
    occ=occupancy(s)
    if any(tuple(q) not in occ for q in v['cells']):raise ValueError('elemento fuori geometria')
    if v['door'] is not None:
        door=v['door'];ends=set(portals(s,door))
        if not set(map(tuple,v['cells']))<=ends:raise ValueError('elemento non coincide con apertura')
        if s['doors'][door]['secret'] and not v['secret']:raise ValueError('apertura segreta non può essere pubblica')
    for j,w in s.get('environment_v4',{}).get('world',{}).items():
        if j==i:continue
        if conflicts(v,w):raise ValueError('volumi solidi sovrapposti')
        if v['door'] is not None and v['door']==w['door']:raise ValueError('doppia descrizione della stessa apertura')

def mutate(s,op,a):
    authorized(a);d=data(s);world=d.setdefault('world',{});i=text(a['id'])
    if op=='feature_set':
        kind=a['kind'];role=a.get('role','detail');secret=a.get('secret',kind in SECRET);door=a.get('door')
        if not isinstance(kind,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,47}',kind):raise ValueError('categoria')
        if kind not in KINDS and a.get('custom') is not True:raise ValueError('categoria nuova: usa custom=True')
        if role not in ('solid','fluid','surface','opening','hazard','entity','detail') or type(secret) is not bool:raise ValueError('ruolo o segreto')
        if kind in SECRET and not secret:raise ValueError('categoria segreta')
        if door is not None:
            if door not in s['doors'] or role!='opening':raise ValueError('apertura')
            if secret and not s['doors'][door]['secret']:raise ValueError('apertura segreta richiede porta segreta')
            secret=secret or s['doors'][door]['secret']
        raw=a['cells'];cells=sorted({point(q) for q in raw})
        if not 1<=len(cells)<=256 or len(cells)!=len(raw):raise ValueError('impronta: 1..256 celle distinte')
        low=mm(a['height_m']);high=mm(a.get('top_m',a['height_m']))
        if high<low or (role=='solid' and high==low):raise ValueError('intervallo verticale')
        # Separate physical role and visibility; no automatic GDR rules or access.
        opaque=a.get('opaque',False);blocks=a.get('blocks',False)
        if type(opaque) is not bool or type(blocks) is not bool:raise ValueError('flag')
        v={'kind':kind,'label':text(a['label']),'cells':[list(q) for q in cells],'low_mm':low,'high_mm':high,'role':role,'secret':secret,'door':door,'opaque':opaque,'blocks':blocks}
        check_feature(s,v,i);world[i]=v;return {'id':i}
    if op=='feature_remove':
        if i not in world:raise ValueError('elemento inesistente')
        del world[i];return {'id':i}
    if op!='feature_observe':raise ValueError('operazione')
    g=a['group'];sg=s['groups'][g];seen=d.setdefault('seen',{}).setdefault(g,{});occ=occupancy(s)
    if a.get('absent') is True:
        old=seen.get(i)
        if old is None:raise ValueError('elemento non osservato')
        cells={point(q) for q in a['cells']}
        if not cells or not cells<=set(map(tuple,(v['at'] for v in old.values()))) or any(occ.get(q)!=sg['room'] for q in cells):raise ValueError('assenza non osservabile')
        if i in world and cells&set(map(tuple,world[i]['cells'])):raise ValueError('elemento ancora presente')
        for q in cells:old.pop(','.join(map(str,q)))
        if not old:del seen[i]
        return {'id':i,'absent':True}
    v=world[i]
    if v['secret'] and a.get('discovered') is not True:raise ValueError('segreto non scoperto')
    if v['door'] is not None and v['door'] not in sg['known_doors']:raise ValueError('apertura non scoperta')
    cells={point(q) for q in a['cells']}
    if not cells or not cells<=set(map(tuple,v['cells'])) or any(occ.get(q)!=sg['room'] for q in cells):raise ValueError('elemento non osservabile nella stanza')
    # Do not expose world ID, hidden extensions, role flags, door IDs or global state.
    height_known=a.get('height_known',True)
    if type(height_known) is not bool:raise ValueError('conoscenza della quota')
    item=seen.setdefault(i,{})
    for q in sorted(cells):item[','.join(map(str,q))]={'kind':v['kind'],'label':v['label'],'at':list(q),'low_mm':v['low_mm'] if height_known else None,'high_mm':v['high_mm'] if height_known else None}
    return {'id':i}

def after(s,op,a):
    if op=='split':
        d=s.get('environment_v4',{}).get('seen',{})
        if a['parent'] in d:d[a['group']]=deepcopy(d[a['parent']])

def project(s,v,g):
    cells={tuple(q) for r in v['rooms'] for q in r['cells']};items=[]
    for observations in s.get('environment_v4',{}).get('seen',{}).get(g,{}).values():
        grouped={}
        for x in observations.values():
            if tuple(x['at']) not in cells:continue
            k=(x['kind'],x['label'],x['low_mm'],x['high_mm']);grouped.setdefault(k,[]).append(x['at'][:])
        for (kind,name,low,high),known in grouped.items():
            items.append({'kind':kind,'label':name,'low_mm':low,'high_mm':high,'cells':sorted(known),'tag':'quota ignota' if low is None else label(low) if low==high else label(low)+' … '+label(high),'basis':'ultima osservazione'})
    if items:v['environment']=items
    return v

def audit(s):
    errors=[]
    for i,v in s.get('environment_v4',{}).get('world',{}).items():
        try:check_feature(s,v,i)
        except (ValueError,KeyError) as e:errors.append(i+': '+str(e))
    return errors

def suggest(s,a):
    from .feature_catalog import MOTIFS
    if a.get('master') is not True:raise ValueError('solo Master')
    count=a.get('count',3);event=a['event'];seed=a['seed'];avoid=a.get('avoid',[])
    if type(count) is not int or not 1<=count<=8 or type(seed) is not int or not isinstance(event,str) or not isinstance(avoid,list) or any(not isinstance(x,str) for x in avoid):raise ValueError('input')
    used=set(avoid);options=[m for m in MOTIFS if m[0] not in used];rng=Random(seed_for(seed,event));rng.shuffle(options)
    return [{'motif':m[0],'elements':list(m[1:4]),'decision':m[4],'status':'proposal_only'} for m in options[:count]]


def probe(s,a):
    if a.get('master') is not True:raise ValueError('solo Master')
    raw=a['cells'];cells=sorted({point(q) for q in raw});occ=occupancy(s)
    if not 1<=len(cells)<=256 or len(cells)!=len(raw) or any(q not in occ for q in cells):raise ValueError('impronta')
    lo=mm(a['height_m']);hi=mm(a['top_m'])
    if hi<=lo:raise ValueError('volume positivo richiesto')
    candidate={'cells':[list(q) for q in cells],'low_mm':lo,'high_mm':hi}
    collisions=[i for i,v in s.get('environment_v4',{}).get('world',{}).items() if i!=a.get('exclude') and v['role']=='solid' and intersects(candidate,v)]
    return {'clear':not collisions,'solid_ids':sorted(collisions),'basis':'solo volumi solidi 2.5D; non prova RAW, traiettoria o autorizzazione al movimento'}

"""Optional absolute height in mm; logical floor index is not physical altitude."""
from decimal import Decimal, InvalidOperation
from copy import deepcopy
from .positions import authorized, key
from .spatial import point, occupancy

LIMIT=10_000_000  # ±10 km, explicit prototype limit

def mm(v):
    if type(v) not in (str,int,float):raise ValueError('quota numerica in metri')
    try:d=Decimal(str(v))*1000
    except (InvalidOperation,ValueError):raise ValueError('quota numerica in metri') from None
    if not d.is_finite() or abs(d)>LIMIT or d!=d.to_integral_value():raise ValueError('quota: precisione 1 mm, limite ±10 km')
    return int(d)

def label(n):
    if n==0:return '0 m'
    sign='+' if n>0 else '-';v=abs(n);return sign+str(v//1000)+((','+f'{v%1000:03d}'.rstrip('0')) if v%1000 else '')+' m'

def data(s):return s.setdefault('altimetry',{})
def surface(s,q):
    d=s.get('altimetry',{});return d.get('surfaces',{}).get(key(q),d.get('floors',{}).get(str(q[2]),0 if q[2]==0 else None))

def local(s,g,q):
    if occupancy(s).get(q)!=s['groups'][g]['room']:raise ValueError('quota non osservabile nell’ambiente corrente')

def mutate(s,op,a):
    authorized(a);d=data(s)
    if op=='floor_height_set':
        f=a['floor'];n=mm(a['height_m'])
        if type(f) is not int or f not in {r['slot'][2] for r in s['rooms'].values()}:raise ValueError('piano inesistente')
        if f==0 and n!=0:raise ValueError('riferimento zero fisso; usa quote locali')
        d.setdefault('floors',{})[str(f)]=n
        check_surfaces(s);return {'height_mm':n}
    if op=='surface_height_set':
        q=point(a['at']);n=mm(a['height_m'])
        if q not in occupancy(s):raise ValueError('cella inesistente')
        d.setdefault('surfaces',{})[key(q)]=n
        check_surfaces(s);return {'height_mm':n}
    if op=='surface_height_observe':
        g=a['group'];q=point(a['at']);local(s,g,q);n=surface(s,q)
        if n is None:raise ValueError('quota non determinata')
        d.setdefault('surface_seen',{}).setdefault(g,{})[key(q)]={'at':list(q),'height_mm':n};return {'height_mm':n}
    i=a['id'];actors=s.get('player',{}).get('actors',{})
    if op=='actor_height_set':
        if i not in actors or a.get('group')!=actors[i]['group']:raise ValueError('attore o autorità')
        n=mm(a['height_m']);d.setdefault('actors',{})[i]=n;return {'height_mm':n}
    if op=='actor_height_observe':
        g=a['group'];v=actors[i];local(s,g,point(v['at']))
        # Existing actor observation must match current location and label; no independent reveal.
        seen=s.get('player',{}).get('actor_seen',{}).get(g,{}).get(i)
        if not seen or seen['at']!=v['at'] or seen['label']!=v['label'] or i not in d.get('actors',{}):raise ValueError('osserva prima il segnalino e stabilisci la quota')
        d.setdefault('actor_seen',{}).setdefault(g,{})[i]={'at':v['at'][:],'label':v['label'],'height_mm':d['actors'][i]};return {'height_mm':d['actors'][i]}
    raise ValueError('operazione')

def after(s,op,a):
    d=s.get('altimetry',{})
    if op=='split':
        for k in ('surface_seen','actor_seen'):
            if a['parent'] in d.get(k,{}):d[k][a['group']]=deepcopy(d[k][a['parent']])
    elif op in ('actor_remove','actor_place'):
        d.get('actors',{}).pop(a['id'],None)
    elif op=='actor_observe':
        # A new observation invalidates the previously memorized height; no stale association.
        d.get('actor_seen',{}).get(a['group'],{}).pop(a['id'],None)

def project(s,v,g):
    d=s.get('altimetry',{});p=s.get('player',{});f=v['floor'];known_cells={tuple(c) for r in v['rooms'] for c in r['cells']}
    elevations=[{**deepcopy(x),'tag':label(x['height_mm']),'basis':'osservata'} for x in d.get('surface_seen',{}).get(g,{}).values() if tuple(x['at']) in known_cells]
    if elevations:v['elevations']=elevations
    # Match the underlying projection order, not labels alone (names can duplicate).
    records=[];world=p.get('actors',{})
    for i,x in p.get('actor_seen',{}).get(g,{}).items():
        if i in world and world[i]['group']==g:continue
        if x['at'][2]==f:records.append((i,False))
    for i,x in world.items():
        if x['group']==g and x['at'][2]==f:records.append((i,True))
    for x,(i,owned) in zip(v.get('actors',[]),records,strict=True):
        if owned:n=d.get('actors',{}).get(i)
        else:
            r=d.get('actor_seen',{}).get(g,{}).get(i,{})
            n=r.get('height_mm') if r.get('at')==x['at'] and r.get('label')==x['label'] else None
        if n is not None:x['height_mm']=n;x['height_tag']=label(n)
    return v

def check_surfaces(s):
    seen={}
    for q in occupancy(s):
        h=surface(s,q)
        if h is None:continue
        p=(q[0],q[1],h)
        if p in seen and seen[p]!=q[2]:raise ValueError('due superfici di piani distinti alla stessa quota')
        seen[p]=q[2]

def audit(s):
    d=s.get('altimetry',{});occ=occupancy(s);errors=[]
    for k in d.get('surfaces',{}):
        if tuple(map(int,k.split(','))) not in occ:errors.append('quota orfana '+k)
    for i in d.get('actors',{}):
        if i not in s.get('player',{}).get('actors',{}):errors.append('quota attore orfana '+i)
    try:check_surfaces(s)
    except ValueError as e:errors.append(str(e))
    return errors

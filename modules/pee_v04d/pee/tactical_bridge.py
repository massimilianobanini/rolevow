"""Explicit Master staging from V0.4A square geometry; no implicit synchronization."""
from .altitude_engine import AltitudeEngine
from .spatial import occupancy
from .positions import portals,key
from .elevation import surface
from .tactical_scene import TacticalScene

def stage(snapshot,*,master=False,unit=None,size=None,diagonal='orthogonal',ambient=True,wall_height_m=3):
    if master is not True:raise ValueError('solo Master')
    old=AltitudeEngine.restore(snapshot);s=old.s;occ=occupancy(s)
    if len(occ)>2500:raise ValueError('staging massimo 2500 celle')
    old_scale=s.get('player',{}).get('scale',{});old_unit=old_scale.get('unit')
    if old_unit in ('m','ft'):
        if unit is not None or size is not None:raise ValueError('non alterare una scala canonica; usa quella esistente')
        unit,size=old_unit,old_scale['units_per_cell']
    if unit is None or size is None:raise ValueError('scala fisica esplicita necessaria')
    if not 0<wall_height_m<=100:raise ValueError('altezza pareti')
    x=TacticalScene(size=size,unit=unit,diagonal=diagonal,ambient=ambient);n=0
    def emit(op,**args):
        nonlocal n;n+=1;return x.apply('stage-'+str(n),op,authorized=True,**args)
    for q,r in sorted(occ.items()):
        h=surface(s,q)
        if h is None:raise ValueError('quota indeterminata: '+str(q))
        cost=s.get('player',{}).get('terrain',{}).get(key(q),{}).get('cost',1)
        emit('cell_set',at=list(q),height_m=h/1000,cost=cost,label='terreno')
    doors={frozenset(portals(s,did)):(did,d) for did,d in s['doors'].items()}
    closed=s.get('features',{}).get('closed',[])
    for q,r in sorted(occ.items()):
        for dx,dy in ((1,0),(0,1)):
            p=(q[0]+dx,q[1]+dy,q[2]);other=occ.get(p)
            if other is None or other==r:continue
            door=doors.get(frozenset((q,p)));did,d=door if door else ('',{})
            lo=min(surface(s,q),surface(s,p))/1000;hi=max(surface(s,q),surface(s,p))/1000+wall_height_m
            emit('wall_set',id='edge-'+str(n),a=list(q),b=list(p),low_m=lo,high_m=hi,open=bool(door and not d['locked'] and did not in closed and not d['secret']),secret=bool(d.get('secret',False)),label='porta' if door else 'parete')
    # No automatic conversion of vertical stairs, actors, secret observations, environmental features, or past events.
    return x,{'cells':len(occ),'walls':len(x.s['walls']),'warning':'staging geometrico non sincronizzato; verifica quote delle pareti, porte segrete, scale, fori, terreno e oggetti prima di PLAY. Non importare conoscenza o risorse implicitamente.'}

"""Public preview uses ONLY the projected observation; Master preview reads world.
Neither function applies damage, saves, conditions or resources.
"""
from .effect_shapes import Shape
from .effect_intersection import classify,decision,actor_result
from .ray_geometry import poly
from .grid_profiles import center
from .spatial import point
from .positions import key

def policy(a):
    p=a.get('policy','intersection')
    if p not in ('center','intersection','half','full'):raise ValueError('criterio')
    return p

def cell_preview(g,c,shape,p,depth,slice_m=None):
    z=c['z']/1000 if slice_m is None else slice_m
    r=classify(shape,poly(g,c['at']),z,z,depth)
    return {'at':list(c['at']),'inclusion':decision(r,p),'lower':r['lower'],'upper':r['upper']}

def player(v,a):
    # Never use secret actor IDs, heights, current positions or the real scene.
    at=point(a['origin']);known={tuple(c['at']):c for c in v['cells']}
    if at not in known:raise ValueError('origine non conosciuta')
    spec=dict(a['effect']);offset=spec.pop('offset_m',[0,0,0]);from .effect_shapes import vector
    dx,dy,dz=vector(offset);x,y=center(v['grid'],at);spec['origin_m']=[x+dx,y+dy,known[at]['z']/1000+dz]
    shape=Shape(spec);p=policy(a);depth=a.get('depth',6)
    if len(known)>2500 or type(depth) is not int or not 0<=depth<=8:raise ValueError('limite anteprima 2500 celle e profondità 0..8')
    from .geometry_math import num
    slice_m=num(a['slice_m']) if 'slice_m' in a else None
    cells=[cell_preview(v['grid'],c,shape,p,depth,slice_m) for c in v['cells']];cells=[r for r in cells if r['inclusion']!='excluded']
    candidates=[]
    for actor in v['actors']:
        if actor['visibility']=='memory':continue
        # Heights unavailable in projected V0.4C observations: no pretend exact hit.
        x,y,z=actor['at'];z0=actor['z']/1000;coords=[]
        for dx,dy in actor['footprint']:
            q=(x+dx,y+dy,z)
            if q in known:coords.append(list(q))
        # For a known floor projection only; aerial/vertical body hits are left to Master.
        hits=[q for q in coords if any(q==r['at'] for r in cells)]
        if 'observed_height_mm' in actor and len(coords)==len(actor['footprint']):
            rr=actor_result(v['grid'],{**actor,'height':actor['observed_height_mm']},shape,p,depth)
            if rr['inclusion']!='excluded':candidates.append({'label':actor['label'],'known_cells':coords,'inclusion':rr['inclusion'],'basis':'volume osservato, propagazione non verificata'})
        elif hits:candidates.append({'label':actor['label'],'known_cells':hits,'inclusion':'projection_only'})
    return {'cells':cells,'actors':candidates,'shape':shape.kind,'slice_m':slice_m,'basis':'anteprima solo celle note; proiezioni, altezza dei bersagli e propagazione da verificare; nessun bersaglio nascosto'}

def master(s,a):
    shape=Shape(a['effect']);p=policy(a);depth=a.get('depth',7);prop=a.get('propagation','none');channel=a.get('channel','effect')
    if len(s['cells'])>2500 or type(depth) is not int or not 0<=depth<=8:raise ValueError('limite anteprima 2500 celle e profondità 0..8')
    if prop not in ('none','direct','around'):raise ValueError('propagazione')
    from .geometry_math import num,vector
    slice_m=num(a['slice_m']) if 'slice_m' in a else None
    cells=[cell_preview(s['grid'],c,shape,p,depth,slice_m) for c in s['cells'].values()];cells=[r for r in cells if r['inclusion']!='excluded']
    prepared=None;reachable=None
    if prop=='direct':
        from .effect_propagation import rays
        prepared=rays(s,channel)
    if prop=='around':
        from .effect_propagation import around
        reachable=set(around(s,a['origin_cell'],[r['at'] for r in cells],max_steps=a['max_steps'],channel=channel))
    results=[]
    for i,b in sorted(s['actors'].items()):
        if i in a.get('exclude',[]):continue
        r=actor_result(s['grid'],b,shape,p,depth)
        if r['inclusion']=='excluded':continue
        if prop=='direct':
            from .effect_propagation import direct
            propagation=direct(s,vector(a.get('launch_m',shape.origin)),r['samples'],channel,prepared)
        elif prop=='around':
            from .tactical_movement import footprint
            propagation='cell_reachable' if reachable&footprint(b,tuple(b['at'])) else 'uncertain'
        else:propagation='not_checked'
        results.append({'actor':i,'inclusion':r['inclusion'],'lower':r['lower'],'upper':r['upper'],'propagation':propagation})
    return {'cells':cells,'actors':results,'slice_m':slice_m,'basis':'solo Master; geometria candidata, eventuali limiti di campionamento; nessuna risoluzione RAW'}

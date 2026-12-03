"""Explicit turn-based hazard diffusion. No autonomous timer or damage rulings."""
from .spatial import features,known

def mutate(s,op,a):
    h=features(s).setdefault('hazards',{})
    if op=='hazard_set':
        r=a['room'];kind=a['kind'];level=a['level']
        if r not in s['rooms'] or kind not in ('smoke','water','gas','fire') or type(level) is not int or not 0<=level<=5:raise ValueError('pericolo')
        h.setdefault(kind,{})[r]=level;return {'room':r,'kind':kind,'level':level}
    if a.get('authorized') is not True:raise ValueError('avanzamento non autorizzato')
    old={k:dict(v) for k,v in h.items()};closed=s.get('features',{}).get('closed',[])
    for kind,levels in old.items():
        for did,d in s['doors'].items():
            if d['locked'] or did in closed:continue
            x,y=d['a'],d['b'];lx=levels.get(x,0);ly=levels.get(y,0)
            if lx>ly+1:h[kind][y]=max(h[kind].get(y,0),lx-1)
            if ly>lx+1:h[kind][x]=max(h[kind].get(x,0),ly-1)
    features(s)['environment_tick']=features(s).get('environment_tick',0)+1
    return {'tick':features(s)['environment_tick']}

def query(s,name,a):
    # Only current room: known remote locations may have changed unseen.
    room=s['groups'][a['group']]['room'];return {k:v.get(room,0) for k,v in s.get('features',{}).get('hazards',{}).items() if v.get(room,0)}

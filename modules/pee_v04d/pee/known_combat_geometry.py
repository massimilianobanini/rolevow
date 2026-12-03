"""Explicitly observed combat dimensions, never uses current hidden opponent data in previews."""
from copy import deepcopy
from .tactical_scene import ident
from .elevation import mm
from .positions import key

def record(s,a):
    observer=ident(a['observer']);target=ident(a['id']);s['actors'][observer];s['actors'][target]
    if observer==target:raise ValueError('propria geometria già disponibile')
    f=s['fog'].get(observer,{})
    if target not in f.get('visible_actors',[]) or target not in f.get('actors',{}):raise ValueError('bersaglio non osservato')
    h=mm(a['observed_body_m'])
    if h<=0:raise ValueError('altezza osservata')
    # Master explicitly provides the observed dimension, not hidden current physical truth.
    d=s.setdefault('known_combat_ext',{}).setdefault(observer,{});d[target]={'observation':deepcopy(f['actors'][target]),'height':h};return True

def project(s,observer,v):
    v=deepcopy(v);own=s['actors'][observer];facts=s.get('known_combat_ext',{}).get(observer,{})
    fog=s['fog'].get(observer,{})
    for t in v['actors']:
        if t['visibility']=='owned':t['observed_height_mm']=own['height'];continue
        if t['visibility']=='memory':continue
        payload={k:t[k] for k in ('at','z','label','footprint')}
        # Do not infer identity from labels alone. Ambiguous identical projections are not enhanced.
        ids=[j for j,x in fog.get('actors',{}).items() if x==payload]
        if len(ids)==1 and ids[0] in facts and facts[ids[0]]['observation']==payload:t['observed_height_mm']=facts[ids[0]]['height']
    return v

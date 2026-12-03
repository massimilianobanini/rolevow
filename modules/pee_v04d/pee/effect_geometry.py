"""Explicit persistent-effect geometry attachments. No spell inference.
Only newly created wall/volume/link/light/region objects can be owned by an effect.
"""
from copy import deepcopy
from .tactical_scene import ident
from .tactical_movement import valid
KINDS={'wall_set':'walls','volume_set':'volumes','link_set':'links','light_set':'lights','region_set':'regions'}

def owners(s):
    return {(r['kind'],r['id']):i for i,e in s.get('effects_ext',{}).get('effects',{}).items() for r in e.get('geometry',[])}

def guard(s,op,a):
    kind=KINDS.get(op,{'wall_state':'walls','volume_remove':'volumes','light_remove':'lights','barrier_projectiles':a.get('kind'),'barrier_effects':a.get('kind')}.get(op))
    if kind and (kind,a.get('id')) in owners(s):raise ValueError('geometria posseduta da effetto: usare API effetto')
    if op=='mechanism_trigger':
        for step in s.get('mechanisms',{}).get(a.get('id'),{}).get('steps',[]):guard(s,step['op'],step)

def attach(scene,s,a):
    e=s['effects_ext']['effects'][a['effect_id']]
    if e['carrier'] is not None:raise ValueError('geometria statica non collegabile a un’aura mobile')
    op=a['operation'];kind=KINDS.get(op);args=deepcopy(a['geometry'])
    if kind is None or not isinstance(args,dict) or 'authorized' in args:raise ValueError('geometria effetto')
    i=ident(args['id'])
    if i in s.get(kind,{}):raise ValueError('non possedere geometria preesistente')
    if len(e.get('geometry',[]))>=64:raise ValueError('limite allegati')
    if e['secret'] and kind in ('walls','volumes','links') and args.get('secret') is not True:raise ValueError('allegato di effetto segreto deve essere celato')
    channels={k:args.pop(k) for k in ('projectiles','effect_blocking') if k in args}
    if channels and (kind not in ('walls','volumes') or any(type(v) is not bool for v in channels.values())):raise ValueError('canali barriera')
    scene._mutate(s,op,args)
    if channels:s[kind][i].update(channels)
    for j,v in s['actors'].items():
        if not valid(s,v,tuple(v['at']),v['z'],j,'walk' if v['grounded'] else None):raise ValueError('geometria effetto collide')
    e.setdefault('geometry',[]).append({'kind':kind,'id':i});return {'attached':True,'basis':'geometria creata e autorizzata; effetti di regole separati'}

def cleanup(s,e):
    for r in e.get('geometry',[]):
        if r['id'] not in s.get(r['kind'],{}):raise ValueError('geometria posseduta mancante: riconciliare')
        del s[r['kind']][r['id']]

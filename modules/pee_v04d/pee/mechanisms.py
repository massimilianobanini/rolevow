"""Explicit, declarative atomic mechanisms. No arbitrary scripts or automatic effects."""
from copy import deepcopy
from .tactical_scene import TacticalScene,ident,flag
from .tactical_movement import valid

def mutate(scene,s,op,a):
    i=ident(a['id']);d=s.setdefault('mechanisms',{})
    if op=='mechanism_set':
        if i in d:raise ValueError('meccanismo già definito')
        steps=a['steps']
        if not isinstance(steps,list) or not 1<=len(steps)<=32:raise ValueError('meccanismo')
        for v in steps:
            if v.get('op')=='wall_state' and set(v)=={'op','id','open'}:
                s['walls'][v['id']];flag(v,'open')
            elif v.get('op')=='ambient_set' and set(v)=={'op','enabled'}:flag(v,'enabled')
            elif v.get('op')=='light_remove' and set(v)=={'op','id'}:s['lights'][v['id']]
            elif v.get('op')=='volume_remove' and set(v)=={'op','id'}:s['volumes'][v['id']]
            else:raise ValueError('operazione meccanismo non ammessa')
        d[i]={'steps':deepcopy(steps),'used':False};return True
    m=d[i]
    if m['used']:raise ValueError('meccanismo monouso già attivato')
    for v in m['steps']:TacticalScene._mutate(scene,s,v['op'],{k:x for k,x in v.items() if k!='op'})
    for j,x in s['actors'].items():
        if not valid(s,x,tuple(x['at']),x['z'],j,'walk' if x['grounded'] else None):raise ValueError('meccanismo collide con creatura')
    m['used']=True
    return {'applied':True,'basis':'geometria autorizzata; effetti di gioco non applicati'}

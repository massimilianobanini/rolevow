"""Master-only effect ledger. No automatic rules effects or damage.
Explicit time (adapter ticks), movement membership transitions, anchored auras, audience announcements.
"""
from copy import deepcopy
from .effect_shapes import Shape,vector,num,sub,norm,EPS
from .effect_intersection import actor_result
from .tactical_scene import ident,flag
from .grid_profiles import center
from .positions import key
from .ray_geometry import poly
from .tactical_movement import footprint

TRIGGERS={'enter','exit','start_turn','end_turn','crossing_uncertain'}
def layer(s):return s.setdefault('effects_ext',{'effects':{},'announcements':{},'tick':0,'turn_events':[],'retired':[]})
def resolved(s,e):
    spec=deepcopy(e['effect'])
    if e.get('carrier') is not None:
        a=s['actors'][e['carrier']];x,y=center(s['grid'],a['at']);dx,dy,dz=e['offset_m'];spec['origin_m']=[x+dx,y+dy,a['z']/1000+dz]
    return spec

def membership(s,e,i):
    if i in e['exclude']:return 'excluded'
    r=actor_result(s['grid'],s['actors'][i],Shape(resolved(s,e)),e['policy'],5)
    return r['inclusion']

def possible_sweep(before,after,e,i,mover):
    """Conservative candidate for narrow zones missed by two endpoint tests.
    Uses enclosing spheres, not exact swept-volume adjudication. Teleports are excluded by caller.
    """
    if i in e['exclude']:return False
    a,b=before['actors'][i],after['actors'][i];g=before['grid'];sh=Shape(resolved(before,e));new=Shape(resolved(after,e))
    displacement=sub(new.origin,sh.origin);x,y=center(g,a['at']);X,Y=center(g,b['at']);delta=sub((X-x,Y-y,(b['z']-a['z'])/1000),displacement)
    if norm(delta)<EPS:return False
    z=a['z']/1000;Z=(a['z']+a['height'])/1000
    for p in footprint(a,tuple(a['at'])):
        cx,cy=center(g,p);mid=(cx+delta[0]/2,cy+delta[1]/2,(z+Z+delta[2])/2)
        vertices=[(u+v*delta[0],w+v*delta[1],h+v*delta[2]) for u,w in poly(g,p) for h in (z,Z) for v in (0,1)]
        if sh.plane is not None and not min(q[2] for q in vertices)-EPS<=sh.plane<=max(q[2] for q in vertices)+EPS:continue
        radius=max(norm(sub(q,mid)) for q in vertices)
        if sh.margin(mid)>=-radius-EPS:return True
    return False

def transitions(before,after,mover,*,teleport=False):
    return transitions_many(before,after,[mover],teleports={mover} if teleport else set())

def transitions_many(before,after,movers,*,teleports=()):
    if not before.get('effects_ext',{}).get('effects'):return []
    out=[]
    for eid,e in sorted(after['effects_ext']['effects'].items()):
        ids=sorted(after['actors']) if e.get('carrier') in movers else sorted(set(movers))
        for i in ids:
            old=membership(before,before['effects_ext']['effects'][eid],i);new=membership(after,e,i)
            if old==new:
                if old in ('excluded','uncertain') and i not in teleports and e.get('carrier') not in teleports and possible_sweep(before,after,e,i,None):out.append({'effect':eid,'actor':i,'trigger':'crossing_uncertain','before':old,'after':new,'basis':'intersezione possibile lungo il segmento, volume conservativo; da valutare nel GDR'})
                continue
            kind='enter' if old=='excluded' and new=='included' else 'exit' if old=='included' and new=='excluded' else 'crossing_uncertain'
            if kind in e['triggers'] or kind=='crossing_uncertain':out.append({'effect':eid,'actor':i,'trigger':kind,'before':old,'after':new,'basis':'solo Master; geometria candidata, propagazione e timing da adapter'})
    return out

def proposal(s,eid,e):
    return {'effect':eid,'candidates':[{'actor':i,'inclusion':r} for i in sorted(s['actors']) if (r:=membership(s,e,i))!='excluded'],'basis':'solo Master; entrata o spostamento effetto non applica conseguenze automaticamente'}

def mutate(s,op,a):
    d=layer(s);effects=d['effects'];i=a.get('id')
    if op=='effect_add':
        i=ident(i)
        if i in effects or i in d['retired']:raise ValueError('ID effetto già usato')
        spec=deepcopy(a['effect']);Shape(spec);carrier=a.get('carrier');offset=vector(a.get('offset_m',[0,0,0]));owner=ident(a['owner']);s['actors'][owner]
        if carrier is not None:s['actors'][carrier]
        elif 'offset_m' in a:raise ValueError('offset solo aura')
        duration=a.get('duration_ticks')
        if duration is not None and (type(duration) is not int or not 1<=duration<=100000):raise ValueError('durata')
        p=a.get('policy','intersection')
        if p not in ('center','intersection','half','full'):raise ValueError('criterio')
        triggers=a.get('triggers',['enter','exit','start_turn','end_turn'])
        if not isinstance(triggers,list) or any(t not in TRIGGERS for t in triggers) or len(triggers)!=len(set(triggers)):raise ValueError('trigger')
        exclude=list(a.get('exclude',[]))
        if len(set(exclude))!=len(exclude) or any(j not in s['actors'] for j in exclude):raise ValueError('esclusioni')
        concentration=a.get('concentration')
        if concentration is not None:ident(concentration)
        tags=a.get('tags',[])
        if not isinstance(tags,list) or len(tags)>32 or len(tags)!=len(set(tags)) or any(not isinstance(t,str) or not t.strip() or len(t)>80 for t in tags):raise ValueError('tag effetto')
        e={'tags':tags,'effect':spec,'owner':owner,'carrier':carrier,'offset_m':list(offset),'policy':p,'exclude':exclude,'triggers':triggers,'end_tick':None if duration is None else d['tick']+duration,'concentration':concentration,'label':ident(a['label']),'secret':flag(a,'secret')}
        effects[i]=e;return proposal(s,i,e)
    if op=='effect_advance':
        tick=a['tick']
        if type(tick) is not int or not d['tick']<tick<=10**9:raise ValueError('tick monotono richiesto')
        d['tick']=tick;expired=sorted(i for i,e in effects.items() if e['end_tick'] is not None and e['end_tick']<=tick)
        for j in expired:remove(s,d,j)
        return {'expired':expired,'tick':tick}
    if op=='effect_concentration_end':
        owner=ident(a['owner']);group=ident(a['concentration']);s['actors'][owner];ids=sorted(j for j,e in effects.items() if e['owner']==owner and e['concentration']==group)
        for j in ids:remove(s,d,j)
        return {'ended':ids}
    if op=='effect_turn':
        actor=ident(a['actor']);s['actors'][actor];turn=ident(a['turn']);trigger=a['trigger']
        if trigger not in ('start_turn','end_turn'):raise ValueError('turno')
        k=[actor,turn,trigger]
        if k in d['turn_events']:raise ValueError('trigger di turno già registrato')
        d['turn_events'].append(k);out=[]
        for j,e in sorted(effects.items()):
            if trigger in e['triggers'] and (r:=membership(s,e,actor))!='excluded':out.append({'effect':j,'actor':actor,'trigger':trigger,'inclusion':r,'basis':'solo Master; conseguenza da risolvere nel GDR'})
        return out
    if op=='effect_forget':
        d['announcements'].get(a['observer'],{}).pop(i,None);return True
    e=effects[i]
    if op=='effect_remove':remove(s,d,i);return True
    if op=='effect_shift':
        if e['carrier'] is not None or e.get('geometry'):raise ValueError('aura legata a creatura o geometria statica posseduta')
        new=deepcopy(e['effect']);new['origin_m']=list(vector(a['origin_m']))
        if 'direction' in a:new['direction']=list(vector(a['direction']))
        Shape(new);before={j:membership(s,e,j) for j in sorted(s['actors'])};e['effect']=new;r=proposal(s,i,e);after={j:membership(s,e,j) for j in sorted(s['actors'])};r['transitions']=[{'actor':j,'before':before[j],'after':after[j],'trigger':'effect_moved','basis':'da risolvere nel GDR'} for j in before if before[j]!=after[j]];return r
    if op=='effect_announce':
        # Only a deliberate observation by Master is exported. Do not refresh live carrier positions.
        observer=ident(a['observer']);s['actors'][observer];spec=resolved(s,e);shape=Shape(spec)
        if e['secret'] and a.get('reveal') is not True:raise ValueError('effetto segreto non autorizzato')
        from .effect_preview import cell_preview
        v=a['view'];known=v['cells'];rs=[cell_preview(v['grid'],c,shape,e['policy'],5) for c in known];visible=[{'at':r['at'],'inclusion':r['inclusion']} for r in rs if r['inclusion']!='excluded' and any(c['at']==r['at'] and c['visibility']!='memory' for c in known)]
        # No hidden origin, dimensions, carrier, internal ID or unknown duration by default.
        announce={'label':ident(a.get('public_label',e['label'])),'cells':visible,'shape':shape.kind}
        if a.get('show_duration') is True:announce['remaining_ticks']=None if e['end_tick'] is None else e['end_tick']-d['tick']
        d['announcements'].setdefault(observer,{})[i]=announce;return True
    raise ValueError('operazione effetto')

def remove(s,d,i):
    if d['effects'][i].get('geometry'):
        from .effect_geometry import cleanup
        cleanup(s,d['effects'][i])
    del d['effects'][i];d['retired'].append(i)
    # Keep last-known announcements; expiry is not secretly reported to an observer.

def projected(s,observer,v):
    known={tuple(c['at']) for c in v['cells']};ann=s.get('effects_ext',{}).get('announcements',{}).get(observer,{})
    return sorted([{'label':a['label'],'shape':a['shape'],'cells':[deepcopy(c) for c in a['cells'] if tuple(c['at']) in known],**({'remaining_ticks_at_announcement':a['remaining_ticks']} if 'remaining_ticks' in a else {}),'basis':'ultima comunicazione autorizzata; durata e posizione non aggiornate automaticamente'} for a in ann.values()],key=repr)

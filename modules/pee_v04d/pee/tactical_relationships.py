"""Additional read-only tactical facts, never automatically grants an advantage."""
from .combat_geometry import distance,default_metric,relation
from .geometry_math import num
from .grid_profiles import center
from .tactical_movement import footprint
from .spatial import point

def query(s,name,a):
    c=s.get('combat_ext',{});p=c.get('profile') or {};g=s['grid'];metric=a.get('metric',p.get('metric',default_metric(g)))
    if name=='formation':
        ids=a['actors'];
        if not isinstance(ids,list) or not 2<=len(ids)<=32 or len(ids)!=len(set(ids)):raise ValueError('formazione')
        return {'pairs':[{'a':i,'b':j,**distance(g,s['actors'][i],s['actors'][j],metric)} for n,i in enumerate(ids) for j in ids[n+1:]],'basis':'solo geometria; nessun bonus automatico'}
    i=a['actor'];s['actors'][i];facts=c.get('facts',{})
    if name=='ranged_proximity':
        if 'within_m' not in a and p.get('ruleset') not in ('dnd2014','dnd2024'):raise ValueError('soglia di vicinanza esplicita per questo profilo')
        within=num(a.get('within_m',1.524),0,10000);out=[]
        for j,f in sorted(facts.items()):
            if j!=i and i in f['hostile_to'] and not f['incapacitated'] and f['sees'].get(i) is not False and distance(g,s['actors'][j],s['actors'][i],metric)['distance_m']<=within+1e-8:out.append({'actor':j,'sees':f['sees'].get(i)})
        return {'candidates':out,'within_m':within,'basis':'vicinanza dichiarata, ostilità e percezione dichiarate; svantaggio ed eccezioni da adapter'}
    if name=='threats':
        out=[]
        for j,f in sorted(facts.items()):
            if j==i or i not in f['hostile_to']:continue
            r=relation(s,j,i,f['reach_m'],metric)
            if r['in_reach']:out.append({'actor':j,'reaction_available':f['reaction_available'],'incapacitated':f['incapacitated'],'sees':f['sees'].get(i),'geometry':r})
        return {'candidates':out,'basis':'solo Master; non rivelare nemici non osservati'}
    raise ValueError('query')

def player_overlay(v,a):
    # The caller selects an origin among known cells. No real actor facts are read.
    p=point(a['origin']);known={tuple(c['at']):c['z'] for c in v['cells']}
    if p not in known:raise ValueError('origine ignota')
    r=num(a['reach_m'],0,10000);g=v['grid'];metric=a.get('metric',default_metric(g));fp=a.get('footprint',[[0,0]])
    if not isinstance(fp,list) or not 1<=len(fp)<=64 or any(not isinstance(x,list) or len(x)!=2 or any(type(z) is not int or abs(z)>8 for z in x) for x in fp):raise ValueError('impronta')
    if any((p[0]+x,p[1]+y,p[2]) not in known for x,y in fp):raise ValueError('impronta non conosciuta')
    src={'at':list(p),'z':known[p],'height':1,'footprint':fp};cells=[]
    for q,z in known.items():
        dst={'at':list(q),'z':z,'height':1,'footprint':[[0,0]]}
        if distance(g,src,dst,metric)['distance_m']<=r+1e-8:cells.append(list(q))
    return {'cells':sorted(cells),'basis':'portata ipotetica da celle note; nessuna verifica bersagli, ostacoli o reazioni nascosti'}

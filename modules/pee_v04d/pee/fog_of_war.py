"""Per-observer memory. Automatic square visibility; manual hex observations require adjudication."""
from copy import deepcopy
from .positions import key
from .spatial import point
from .grid_profiles import center
from .engine import load

def observe(s,i,a):
    o=s['actors'][i];d=s['fog'].setdefault(i,{'cells':{},'actors':{},'visible':[],'visible_actors':[]});known=set(s['discovered'].get(i,[]));manual=s['grid']['kind']!='square'
    if manual:
        if a.get('manual') is not True:raise ValueError('esagoni: osservazione esplicita del Master richiesta')
        cs={key(point(q)) for q in a.get('cells',[])};ids=set(a.get('actors',[]))
        if not cs<=s['cells'].keys() or not ids<=s['actors'].keys():raise ValueError('osservazione')
    else:
        if len(s['cells'])>2500:raise ValueError('limite prototipo: 2500 celle')
        v=load('vision3d');cs={k for k,x in s['cells'].items() if v.visible(s,o,v.xyz(s,x['at'],x['z']+100))};ids={j for j,x in s['actors'].items() if v.visible(s,o,v.xyz(s,x['at'],x['z']+x['eye']))}
    return record(s,i,cs,ids)

def record(s,i,cs,ids,*,precise=False):
    o=s['actors'][i];d=s['fog'].setdefault(i,{'cells':{},'actors':{},'visible':[],'visible_actors':[]});known=set(s['discovered'].get(i,[]))
    cs.add(key(o['at']));ids.add(i)
    ids={j for j in ids if j==i or not s['actors'][j]['secret'] or 'actors:'+j in known}
    d['visible']=sorted(cs);d['visible_actors']=sorted(ids)
    for k in cs:d['cells'][k]=deepcopy(s['cells'][k])
    # Forget stale token positions when re-observed empty; hidden live motion not disclosed.
    for j,x in list(d['actors'].items()):
        if not precise and key(x['at']) in cs and j not in ids:del d['actors'][j]
    for j in ids:
        x=s['actors'][j];d['actors'][j]={k:deepcopy(x[k]) for k in ('at','z','label','footprint')}
    # Wall/object data must be expressly observed; never expose global ID or hidden opening.
    for kind in ('walls','volumes','links'):
        mem=d.setdefault(kind,{})
        for j,x in s[kind].items():
            hidden=x['secret'] and kind+':'+j not in known
            if hidden and kind!='walls':continue
            p=x.get('a',x.get('cells',[None])[0]);q=x.get('b',p)
            if kind=='walls':
                if key(p) not in cs and key(q) not in cs:continue
                if key(p) not in cs:p,q=q,p
                # A concealed door appears as an ordinary barrier, never as a door control.
                mem[j]={'a':list(p),'direction':[b-a for a,b in zip(p,q)],'low':x['low'],'high':x['high'],'open':False if hidden else x['open'],'label':'parete' if hidden else x['label']}
                continue
            if p is None or key(p) not in cs or key(q) not in cs:continue
            if kind=='volumes':
                subset=[c for c in x['cells'] if key(c) in cs]
                mem[j]={'label':x['label'],'cells':subset,'low':x['low'],'high':x['high']}
            else:mem[j]={k:deepcopy(x[k]) for k in ('a','b','z1','z2','mode')}
    return {'observed':True}

def share(s,a):
    src,dst=a['from'],a['to'];s['actors'][src];s['actors'][dst]
    if src==dst or src not in s['fog']:raise ValueError('condivisione')
    source=s['fog'][src];d=s['fog'].setdefault(dst,{'cells':{},'actors':{},'visible':[],'visible_actors':[]})
    # Only terrain memory, not live vision, actor locations or undiscovered secret flags.
    for k,v in source['cells'].items():d['cells'].setdefault(k,deepcopy(v))
    return True

def view(s,i):
    o=s['actors'][i];d=s['fog'].get(i,{});cs=set(d.get('visible',[]));ids=set(d.get('visible_actors',[]));cells=[];actors=[]
    for k,v in sorted(d.get('cells',{}).items()):cells.append({**deepcopy(v),'visibility':'visible_at_last_observation' if k in cs else 'memory'})
    for j,v in sorted(d.get('actors',{}).items()):
        if j!=i:actors.append({**deepcopy(v),'visibility':'visible_at_last_observation' if j in ids else 'memory'})
    actors.append({k:deepcopy(o[k]) for k in ('at','z','label','footprint')}|{'visibility':'owned'})
    return {'grid':deepcopy(s['grid']),'cells':cells,'actors':actors,**{kind:sorted((deepcopy(x) for x in d.get(kind,{}).values()),key=lambda x:repr(sorted(x.items()))) for kind in ('walls','volumes','links')},'basis':'ultima osservazione autorizzata; non stato live'}

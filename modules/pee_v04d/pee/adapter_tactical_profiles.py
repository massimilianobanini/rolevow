"""Version-locked, small advisory conditions. The adapter supplies all non-geometric facts.
No automatic damage, advantage, action cost or reaction consumption.
"""
from .combat_geometry import distance,default_metric,relation
from .geometry_math import num
from .tactical_scene import ident,flag

def config(s,a):
    ruleset=ident(a['ruleset']);metric=a.get('metric',default_metric(s['grid']))
    allowed=('grid_equal','grid_orthogonal','grid_alternating','euclidean_centers','physical_gap') if s['grid']['kind']=='square' else ('hex','euclidean_centers','physical_gap')
    if metric not in allowed:raise ValueError('metrica incompatibile')
    if ruleset=='generic' and 'metric' not in a:raise ValueError('metrica esplicita per profilo generico')
    if ruleset not in ('dnd2014','dnd2024','generic'):raise ValueError('adapter non verificato: usa generic con ruling esplicito')
    return {'ruleset':ruleset,'metric':metric,'flanking_enabled':flag(a,'flanking_enabled'),'basis':'profilo dichiarato dal tavolo, non certificazione RAW'}

def facts(s,a):
    i=ident(a['id']);s['actors'][i];reach=num(a['reach_m'],0,1000);hostile=list(a.get('hostile_to',[]))
    if len(set(hostile))!=len(hostile) or i in hostile or any(j not in s['actors'] for j in hostile):raise ValueError('ostilità')
    allies=list(a.get('allies',[]))
    if len(set(allies))!=len(allies) or i in allies or any(j not in s['actors'] for j in allies) or set(allies)&set(hostile):raise ValueError('alleati')
    sees=a.get('sees',{})
    if not isinstance(sees,dict) or any(j not in s['actors'] or type(v) is not bool for j,v in sees.items()):raise ValueError('percezione fornita dall’adapter')
    return {'reach_m':reach,'hostile_to':hostile,'allies':allies,'reaction_available':flag(a,'reaction_available'),'incapacitated':flag(a,'incapacitated'),'sees':dict(sees),'reaction_on_exit':flag(a,'reaction_on_exit',s['combat_ext']['profile']['ruleset'] in ('dnd2014','dnd2024')),'reaction_on_enter':flag(a,'reaction_on_enter'),'heading':num(a.get('heading_deg',0),-360,360)}

def windows(s,actor,new,cause,suppress,reactor_new=None):
    c=s['combat_ext'];profile=c.get('profile')
    if not profile:return []
    if cause not in ('self','forced','fall','teleport','reaction','mounted','unknown'):raise ValueError('causa movimento')
    if suppress:return []
    if profile['ruleset'] in ('dnd2014','dnd2024') and cause in ('forced','fall','teleport'):return []
    old=s['actors'][actor];out=[]
    for i,f in sorted(c['facts'].items()):
        if i==actor or actor not in f['hostile_to'] or not f['reaction_available'] or f['incapacitated'] or f['sees'].get(actor) is False:continue
        a=s['actors'][i];g=s['grid'];metric=profile['metric'];r=f['reach_m']
        before=distance(g,a,old,metric)['distance_m']<=r+1e-8;after=distance(g,(reactor_new or {}).get(i,a),new,metric)['distance_m']<=r+1e-8
        kind='exit_reach' if before and not after and f['reaction_on_exit'] else 'enter_reach' if after and not before and f['reaction_on_enter'] else None
        if kind:out.append({'reactor':i,'mover':actor,'trigger':kind,'reach_m':r,'visibility_fact':f['sees'].get(actor),'cause':cause,'basis':'candidata pre-movimento; conferma regole, linea di attacco e reazione nel GDR'})
    return out

def sneak(s,a):
    """D&D-style eligibility preview only, actual weapon/turn/facts provided by adapter."""
    from .tactical_scene import flag
    c=s.get('combat_ext',{});profile=c.get('profile') or {};ruleset=profile.get('ruleset')
    if ruleset not in ('dnd2014','dnd2024'):raise ValueError('profilo attacco furtivo non disponibile')
    attacker,target=a['attacker'],a['target'];s['actors'][attacker];s['actors'][target]
    advantage=flag(a,'advantage');disadvantage=flag(a,'disadvantage');eligible_weapon=flag(a,'eligible_weapon');unused=flag(a,'unused_this_turn');hit=flag(a,'hit')
    if advantage and disadvantage:raise ValueError('fornire vantaggio/svantaggio effettivi dopo compensazione')
    neighbors=[]
    for i,f in c['facts'].items():
        if i in (attacker,target) or f['incapacitated']:continue
        # The 2014 text refers to another enemy of the target; 2024 refers to an ally of the rogue.
        if ruleset=='dnd2014' and target not in f['hostile_to']:continue
        if ruleset=='dnd2024' and i not in c['facts'].get(attacker,{}).get('allies',[]):continue
        if distance(s['grid'],s['actors'][i],s['actors'][target],profile['metric'])['distance_m']<=1.524+1e-8:neighbors.append(i)
    candidate=eligible_weapon and unused and hit and not disadvantage and (advantage or bool(neighbors))
    return {'candidate':candidate,'adjacent_supporters':sorted(neighbors),'supporter_rule':'enemy_of_target' if ruleset=='dnd2014' else 'ally_of_attacker','basis':'dati effettivi forniti dall’adapter; non applica danni né consuma capacità'}

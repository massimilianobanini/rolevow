"""Whitelisted projection. World IDs are never rendered as room labels."""
from .spatial import footprint
from .positions import eye,portals
from copy import deepcopy

def project(s,a):
    g=a['group'];sg=s['groups'][g];p=s.get('player',{});f=s.get('features',{});at=eye(s,g);floor=a.get('floor',at[2])
    if type(floor) is not int:raise ValueError('piano')
    ids=sg['known_rooms'];floors=sorted({s['rooms'][r]['slot'][2] for r in ids})
    if floor not in floors:raise ValueError('piano non conosciuto')
    names={r:f'S{n+1}' for n,r in enumerate(ids)}
    rooms=[];doors=[]
    for r in ids:
        if s['rooms'][r]['slot'][2]!=floor:continue
        rooms.append({'label':names[r],'kind':s['rooms'][r]['kind'],'cells':[list(c) for c in sorted(footprint(s,r))],'anchor':s['rooms'][r]['slot'][:],'current':r==sg['room']})
    for did in sg['known_doors']:
        d=s['doors'][did];pa,pb=portals(s,did)
        current=sg['room'] in (d['a'],d['b']);locked=d['locked'] if current else sg['door_observations'].get(did)
        closed=did in f.get('closed',[]) if current else sg.get('closed_observations',{}).get(did)
        for r,q,other,end in ((d['a'],pa,d['b'],pb),(d['b'],pb,d['a'],pa)):
            if r not in names or q[2]!=floor:continue
            if other in names and end[2]==floor and r==d['b']:continue
            delta=[y-x for x,y in zip(q,end)]
            doors.append({'at':list(q),'direction':delta,'state':'locked' if locked else 'closed' if closed else 'open' if closed is False else 'unknown', 'memory':not current,'destination_known':other in names})
    # Observations never follow live hidden movement; no true-state ID or stale-change signal.
    markers=[{**deepcopy(v),'memory':True} for v in p.get('observations',{}).get(g,{}).values() if v['at'][2]==floor]
    notes=[deepcopy(v) for v in p.get('notes',{}).get(g,{}).values() if v['at'][2]==floor]
    terrain=[deepcopy(v) for v in p.get('terrain_seen',{}).get(g,{}).values() if v['at'][2]==floor]
    trail=[v[:] for v in p.get('trails',{}).get(g,[]) if v[2]==floor]
    # Filter by floor in renderer; never join separated trail segments across floors.
    segments=[];last=None
    for v in p.get('trails',{}).get(g,[]):
        if v[2]!=floor:last=None;continue
        if last is None:segments.append([])
        segments[-1].append(v[:]);last=v
    actors=[]
    if p.get('actor_seen',{}).get(g) or any(v['group']==g for v in p.get('actors',{}).values()):
        from .actors import project as actor_project
        actors=actor_project(s,g,floor)
    return {'actors':actors,'floor':floor,'floors':floors,'rooms':rooms,'doors':doors,'markers':markers,'notes':notes,'terrain':terrain,'trail_segments':segments,'position':list(at) if at[2]==floor else None,'position_basis':'exact_cell' if g in p.get('positions',{}) else 'room_anchor','scale':deepcopy(p.get('scale',{'unit':'celle','units_per_cell':1}))}

def query(s,name,a):return project(s,a)

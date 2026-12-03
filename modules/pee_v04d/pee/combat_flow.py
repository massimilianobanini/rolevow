"""Private path proposals and interrupt/resume transaction logic.
Every step validated before committing. Reactions are never automatically consumed.
"""
from copy import deepcopy
from .legacy import canonical
from .tactical_scene import TacticalScene,number,flag,ident,cell
from .tactical_movement import valid
from .elevation import mm
from .positions import key
from .adapter_tactical_profiles import windows

def layer(s):return s.setdefault('combat_ext',{'facts':{},'profile':None,'pending':None,'associations':{},'retired_windows':[]})

def move(scene,s,a):
    c=layer(s);i=ident(a['id']);actor=s['actors'][i];path=a['path'];cause=a.get('cause','self');suppress=flag(a,'suppress_reactions');charged=flag(a,'charge_budget',True)
    if cause not in ('self','forced','fall','teleport','reaction','mounted','unknown'):raise ValueError('causa')
    if cause in ('self','reaction','mounted') and not charged and i in s.get('budgets',{}):raise ValueError('movimento volontario con budget non aggirabile')
    if not isinstance(path,list) or not 1<=len(path)<=100 or cause=='teleport' and len(path)!=1:raise ValueError('percorso')
    if any(i in (v['a'],v['b']) and v['kind']!='formation' for v in c['associations'].values()):raise ValueError('relazione spaziale attiva: risolvere movimento accoppiato o rimuovere esplicitamente')
    b=s.get('budgets',{}).get(i);turn=a.get('turn')
    if charged and b and turn!=b['turn']:raise ValueError('turno non attivo')
    pending=c['pending'];completed=0;total=0.;proposals=[];interrupted=False
    for step in path:
        if not isinstance(step,dict) or set(step)-{'to','height_m','mode','long_link_review'}:raise ValueError('passo')
        sig=canonical({'actor':i,'from':actor['at'],'z':actor['z'],'step':step,'cause':cause,'suppress':suppress,'charged':charged,'turn':turn})
        if pending and (pending['signature']!=sig or pending['state']!='approved'):raise ValueError('finestra di reazione pendente: risolvere o annullare prima di avanzare')
        # Validate into draft, including collisions, links, budget and terrain events, before stopping on reaction.
        trial=deepcopy(s)
        if cause=='teleport':
            target=cell(trial,step['to']);Z=mm(step['height_m']);m=step.get('mode','walk');v=trial['actors'][i]
            if charged:raise ValueError('costo teletrasporto da adapter; non usare budget di cammino')
            if m not in v['modes'] or not valid(trial,v,target,Z,i,m):raise ValueError('arrivo teletrasporto non valido')
            previous=deepcopy(v);v.update(at=list(target),z=Z,grounded=trial['cells'][key(target)]['surface'] and trial['cells'][key(target)]['z']==Z)
            result={'cost_cells':0,'at':list(target),'height_mm':Z}
            if trial.get('regions'):
                from .scene_regions import changes
                result['master_proposals']=changes(trial,previous,v)
        else:
            # Long links can cross a threat/zone without endpoint change. Require explicit intermediate steps or manual review.
            from .grid_profiles import center
            from math import dist
            p=actor['at'];q=step['to'];scale=float(s['grid']['size_m']);dz=abs(mm(step['height_m'])-actor['z'])/1000
            long_link=dist(center(s['grid'],p),center(s['grid'],q))>scale*1.415 or dz>scale+1e-8
            if long_link and (c.get('profile') or s.get('effects_ext',{}).get('effects')) and step.get('long_link_review') is not True:raise ValueError('link lungo: suddividere in segmenti o attestare revisione manuale degli attraversamenti')
            args={'id':i,**{k:v for k,v in step.items() if k!='long_link_review'}}
            if charged and b:args['budget']=b['remaining']
            result=TacticalScene._mutate(scene,trial,'move',args)
            if not charged:trial['actors'][i]['parity']=actor['parity']
        new=trial['actors'][i];ws=windows(s,i,new,cause,suppress)
        approved=pending['windows'] if pending else []
        if any(w not in approved for w in ws):
            c['pending']={'signature':sig,'actor':i,'windows':ws,'state':'waiting'}
            proposals+=ws;interrupted=True;break
        if pending:c['pending']=None;pending=None
        # Any effect transitions are Master-only. Only actual committed steps generate them.
        extra=[]
        if s.get('effects_ext',{}).get('effects'):
            from .persistent_effects import transitions
            extra=transitions(s,trial,i,teleport=cause=='teleport')
        s['actors'][i]=actor=deepcopy(new)
        amount=result['cost_cells'] if charged else 0.
        if b:b['remaining']=max(0.,b['remaining']-amount)
        total+=amount;completed+=1;proposals+=result.get('master_proposals',[])+extra
        if result.get('master_proposals') or extra:interrupted=True;break
    return {'steps_completed':completed,'cost_cells':total,'remaining':None if b is None else b['remaining'],'at':list(actor['at']),'height_mm':actor['z'],'master_proposals':proposals,'interrupted':interrupted,'reaction_pending':c['pending'] is not None,'basis':'solo Master; non inoltrare risultati privati al giocatore'}

def resolve(s,a):
    c=layer(s);p=c['pending'];decision=a['decision'];ident(a['receipt'])
    if not p or p['state']!='waiting' or p['actor']!=a['actor']:raise ValueError('nessuna finestra in attesa')
    if decision=='cancel':c['pending']=None;return {'cancelled':True}
    if decision!='resume':raise ValueError('decisione')
    p['state']='approved';return {'approved_one_step':True}

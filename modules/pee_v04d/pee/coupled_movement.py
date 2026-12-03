"""One-step coupled ground translation of physically separate linked actors.
No inferred grapple speed, carry capacity or mount support. Master supplies explicit costs.
"""
from copy import deepcopy
from .legacy import canonical
from .tactical_scene import TacticalScene,flag,ident,number
from .tactical_movement import valid
from .grid_profiles import neighbors
from .adapter_tactical_profiles import windows
from .combat_flow import layer
from .combat_geometry import distance,default_metric

def move(scene,s,a):
    c=layer(s);rel=c['associations'][a['id']];ids=[rel['a'],rel['b']]
    if rel['kind'] not in ('grapple','formation','carry'):raise ValueError('cavalcatura: supporto dinamico non disponibile')
    delta=a['delta'];
    if not isinstance(delta,list) or len(delta)!=2 or any(type(x) is not int or abs(x)>1 for x in delta) or delta==[0,0]:raise ValueError('delta')
    if any(not s['actors'][i]['grounded'] for i in ids):raise ValueError('solo traslazione a terra')
    costs=a['costs'];causes=a['causes'];turns=a.get('turns',{});suppression=a.get('suppress',{})
    if set(costs)!=set(ids) or set(causes)!=set(ids) or any(causes[i] not in ('self','forced','reaction') for i in ids) or set(suppression)-set(ids) or any(type(v) is not bool for v in suppression.values()):raise ValueError('costi/causa forniti da adapter per ogni attore')
    if any({v['a'],v['b']}&set(ids) and j!=a['id'] and v['kind']!='formation' for j,v in c['associations'].items()):raise ValueError('associazioni sovrapposte')
    signature=canonical({'group':a['id'],'from':[(i,s['actors'][i]['at'],s['actors'][i]['z']) for i in ids],'delta':delta,'costs':costs,'causes':causes,'turns':turns,'suppress':suppression});p=c['pending']
    if p and (p['signature']!=signature or p['state']!='approved'):raise ValueError('reazione pendente')
    trial=deepcopy(s);new={};proposals=[];ws=[];paid={}
    for i in ids:
        v=s['actors'][i];q=[v['at'][0]+delta[0],v['at'][1]+delta[1],v['at'][2]]
        # Equal translation preserves relative body separation during the continuous segment.
        one=deepcopy(s);one['actors'].pop(next(j for j in ids if j!=i));r=TacticalScene._mutate(scene,one,'move',{'id':i,'to':q,'height_m':v['z']/1000});new[i]=one['actors'][i]
        # Costs from the adapter may include a drag multiplier. No voluntary zero budget bypass.
        amount=number(costs[i],0,10000);b=s.get('budgets',{}).get(i)
        if causes[i]!='forced' and amount+1e-8<r['cost_cells']:raise ValueError('costo volontario inferiore al costo geometrico')
        if b and amount and (turns.get(i)!=b['turn'] or amount>b['remaining']+1e-8):raise ValueError('budget insufficiente o turno non attivo')
        if causes[i]=='forced':new[i]['parity']=v['parity']
        paid[i]=amount;proposals+=r.get('master_proposals',[]);trial['actors'][i]=new[i]
    for i,v in trial['actors'].items():
        if not valid(trial,v,tuple(v['at']),v['z'],i,'walk' if v['grounded'] else None):raise ValueError('collisione finale gruppo')
    for i in ids:ws+=windows(s,i,new[i],causes[i],suppression.get(i,False),reactor_new=new)
    if any(w not in (p['windows'] if p else []) for w in ws):
        c['pending']={'signature':signature,'actor':ids[0],'windows':ws,'state':'waiting'};return {'committed':False,'master_proposals':ws,'reaction_pending':True}
    if s.get('effects_ext',{}).get('effects'):
        from .persistent_effects import transitions_many
        proposals+=transitions_many(s,trial,ids)
    c['pending']=None;s['actors'].update(deepcopy(new))
    for i,amount in paid.items():
        if i in s.get('budgets',{}):s['budgets'][i]['remaining']=max(0,s['budgets'][i]['remaining']-amount)
    return {'committed':True,'paid':paid,'master_proposals':proposals,'reaction_pending':False,'basis':'traslazione a terra, relazione e costi dichiarati dal Master'}

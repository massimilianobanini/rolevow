"""Adapter-supplied movement allowance, in cell-cost units. No automatic RAW."""
from .tactical_scene import number,ident
from .positions import key

def mutate(scene,s,op,a):
    from .tactical_scene import TacticalScene
    i=a['id'];s['actors'][i];budgets=s.setdefault('budgets',{})
    if op=='budget_set':
        if i in budgets:raise ValueError('budget esistente; reset esplicito')
        amount=number(a['allowance'],0,10000);budgets[i]={'remaining':amount,'allowance':amount,'turn':ident(a['turn'])};return dict(budgets[i])
    b=budgets[i]
    if op=='budget_reset':
        turn=ident(a['turn']);amount=number(a['allowance'],0,10000)
        if turn==b['turn'] or turn in b.get('past',[]):raise ValueError('turno già usato')
        b.setdefault('past',[]).append(b['turn']);b.update(turn=turn,allowance=amount,remaining=amount);s['actors'][i]['parity']=0;return dict(b)
    if a.get('turn')!=b['turn']:raise ValueError('turno non attivo')
    path=a['path']
    if not isinstance(path,list) or not 1<=len(path)<=100:raise ValueError('percorso')
    total=0;proposals=[];completed=0
    for step in path:
        if set(step)-{'to','height_m','mode'}:raise ValueError('passo')
        r=TacticalScene._mutate(scene,s,'move',{'id':i,'budget':b['remaining']-total,**step});total+=r['cost_cells'];completed+=1;proposals+=r.get('master_proposals',[])
        # Stop on first material new consequence; no following steps committed.
        if r.get('master_proposals'):break
    b['remaining']=max(0,b['remaining']-total)
    return {'steps_completed':completed,'cost_cells':total,'remaining':b['remaining'],'at':list(s['actors'][i]['at']),'master_proposals':proposals,'interrupted':bool(proposals)}

"""Private read-only projection of an existing encounter; no state store or rules engine."""
from memory_view import need, ident, text, Invalid

MAX_ACTORS = 128
MAX_VALUE = 10**9


def integer(x, lo=0, hi=MAX_VALUE):
    need(type(x) is int and lo <= x <= hi)
    return x


def shape(x, keys):
    need(type(x) is dict and set(x) == set(keys.split()))


def validate(data):
    shape(data, 'campaign encounter revision round order current pending actors')
    for key in ('campaign', 'encounter', 'revision'): ident(data[key])
    integer(data['round'], 1)
    actors, order = data['actors'], data['order']
    need(type(actors) is dict and 1 <= len(actors) <= MAX_ACTORS)
    need(type(order) is list and 1 <= len(order) <= len(actors))
    for actor in order: ident(actor)
    need(len(set(order)) == len(order) and set(order) <= set(actors))
    ident(data['current']); need(data['current'] in order)
    pending = data['pending']
    need(type(pending) is list and len(pending) <= 64)
    for entry in pending: text(entry, 300)
    effect_ids = set()
    for key, row in actors.items():
        ident(key); shape(row, 'label initiative resources effects reaction')
        text(row['label'], 200)
        if row['initiative'] is not None: integer(row['initiative'], -MAX_VALUE)
        need(type(row['reaction']) is str and row['reaction'] in ('available', 'spent', 'unknown', 'not-applicable'))
        resources, effects = row['resources'], row['effects']
        need(type(resources) is dict and len(resources) <= 32)
        for name, val in resources.items():
            ident(name); shape(val, 'value max'); integer(val['max']); integer(val['value'], 0, val['max'])
        need(type(effects) is list and len(effects) <= 64)
        for effect in effects:
            shape(effect, 'id label source status concentration expiry')
            eid = ident(effect['id']); need(eid not in effect_ids); effect_ids.add(eid)
            text(effect['label'], 200); text(effect['source'], 200)
            need(type(effect['status']) is str and effect['status'] in ('active', 'pending', 'ended'))
            need(type(effect['concentration']) is bool)
            if effect['expiry'] is not None: text(effect['expiry'], 300)
    return data


def bound(data, *, campaign, encounter, revision, private_master=False):
    # Authorization is verified by caller, not by this boolean. Never use as an ACL.
    need(private_master is True)
    for value in (campaign, encounter, revision): ident(value)
    validate(data)
    need((data['campaign'], data['encounter'], data['revision']) == (campaign, encounter, revision))
    return data


def view(data, **context):
    """Only a private Master display. No public export, no inferred turn or effect."""
    bound(data, **context)
    rows = []
    for key in data['order']:
        row = data['actors'][key]
        rows.append(dict(id=key, label=row['label'], initiative=row['initiative'], current=key==data['current'],
                         resources={k:dict(v) for k,v in row['resources'].items()},
                         effects=[dict(e) for e in row['effects'] if e['status']!='ended'], reaction=row['reaction']))
    return dict(round=data['round'], actors=rows, pending=list(data['pending']),
                off_order=len(data['actors'])-len(data['order']))


def next_turn(data, **context):
    """Preview the next recorded slot, never adjudicate or auto-expire anything."""
    bound(data, **context)
    if data['pending']:
        return {'status':'blocked', 'pending':list(data['pending'])}
    i = data['order'].index(data['current'])
    rollover = i == len(data['order'])-1
    rnd = integer(data['round'] + int(rollover), 1)
    nxt = data['order'][(i+1)%len(data['order'])]
    return {'status':'preview', 'from':data['current'], 'to':nxt, 'round':rnd, 'revision':data['revision']}


def resource_delta(data, actor, resource, delta, **context):
    """Preview only the FINAL net delta supplied by an authorized table/adapter.
    No armor/temp HP/resistance/overflow/house-rule semantics or implicit clamp.
    """
    bound(data, **context); ident(actor); ident(resource); integer(delta, -MAX_VALUE)
    need(actor in data['actors'] and resource in data['actors'][actor]['resources'])
    need(not data['pending'])  # resolve in authoritative engine, not through this shortcut
    val = data['actors'][actor]['resources'][resource]
    after = integer(val['value']+delta, 0, val['max'])
    return {'status':'preview', 'actor':actor, 'resource':resource, 'before':val['value'], 'after':after, 'delta':delta, 'revision':data['revision']}


def correction(data, event, corrected_after, *, dependencies_reviewed=False, **context):
    """Compute a compensating delta for one isolated, already applied resource event.
    Caller must independently verify provenance, event identity, dependency review and authority.
    Cannot prove absence of downstream effects; never mutates or undoes the event.
    """
    bound(data, **context); need(dependencies_reviewed is True)
    shape(event, 'id campaign encounter actor resource before after max')
    ident(event['id']); ident(event['actor']); ident(event['resource'])
    need(event['campaign']==data['campaign'] and event['encounter']==data['encounter'])
    integer(event['max']); integer(event['before'],0,event['max']); integer(event['after'],0,event['max']); integer(corrected_after,0,event['max'])
    need(event['actor'] in data['actors'] and event['resource'] in data['actors'][event['actor']]['resources'])
    val=data['actors'][event['actor']]['resources'][event['resource']]
    need(val['value']==event['after'] and val['max']==event['max'])
    result=resource_delta(data,event['actor'],event['resource'],corrected_after-event['after'],**context)
    result['corrects']=event['id']; return result


def encounter_budget(groups, limit, *, additive_model, private_master):
    """Arithmetic only, with an explicitly declared additive model; no balance guarantee."""
    need(private_master is True and additive_model is True)
    integer(limit, 1)
    need(type(groups) is list and 1 <= len(groups) <= 128)
    seen=set(); total=0; count=0
    for g in groups:
        shape(g,'id count weight'); ident(g['id']); need(g['id'] not in seen); seen.add(g['id'])
        n=integer(g['count'],1,128); w=integer(g['weight'],0)
        count+=n; need(count<=128); total+=n*w; need(total<=MAX_VALUE)
    return {'total':total,'limit':limit,'remaining':limit-total,'comparison':'above' if total>limit else 'equal' if total==limit else 'below','count':count,'official_balance_verified':False,'committed':False}


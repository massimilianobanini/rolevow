"""Read-only planning from caller-reviewed private Master projections.
No clock, state store, game adjudication, monitoring or authorization mechanism.
"""
from memory_view import need, ident, text

MAX_MIN = 1440
MAX_TICK = 10**9


def integer(v, lo, hi):
    need(type(v) is int and lo <= v <= hi)
    return v


def envelope(data, fields, campaign, revision, private_master):
    need(private_master is True)
    need(type(data) is dict and set(data) == {'campaign','revision'} | set(fields))
    ident(campaign); ident(revision)
    need(data['campaign'] == campaign and data['revision'] == revision)


def time_plan(data, *, campaign, revision, private_master=False):
    """Ordered alternatives, not sequential tasks. All durations caller estimates.
    Caller supplies whether a protected decision is pending; unknown is None.
    No selection authorizes a scene skip, state change or duration guarantee.
    """
    envelope(data, {'remaining','reserve','pending','options'}, campaign, revision, private_master)
    remaining, reserve, pending = data['remaining'], data['reserve'], data['pending']
    if remaining is not None: integer(remaining,0,MAX_MIN)
    integer(reserve,0,MAX_MIN)
    need(pending is None or type(pending) is bool)
    options = data['options']
    need(type(options) is list and len(options)<=32)
    seen=set()
    for o in options:
        need(type(o) is dict and set(o)=={'id','label','estimate','safe'})
        key=ident(o['id']);need(key not in seen);seen.add(key)
        text(o['label'],200)
        if o['estimate'] is not None: integer(o['estimate'],1,MAX_MIN)
        # safe=True means caller reviewed this alternative as preserving decisions/rules.
        need(type(o['safe']) is bool)
    budget=None if remaining is None else max(0,remaining-reserve)
    out={'remaining':remaining,'reserve':reserve,'available':budget,'status':None,'suggestion':None,'committed':False,'basis':'caller-estimates'}
    if pending is not False:
        out['status']='decision-pending' if pending else 'decision-state-unknown';return out
    if remaining is None:
        out['status']='time-unknown';return out
    for o in options:
        if o['safe'] and o['estimate'] is not None and o['estimate']<=budget:
            out['status']='candidate';out['suggestion']={k:o[k] for k in ('id','label','estimate')};return out
    out['status']='no-fit';return out


def spotlight(data, *, campaign, revision, private_master=False):
    """Rank only declared comparable observations, never inferred attention or feelings.
    count is meaningful opportunities offered in the same declared window, not words or turns.
    willing is explicit yes/no/unknown; unknown does not establish consent.
    """
    envelope(data, {'window','actors'}, campaign, revision, private_master)
    text(data['window'],200)
    actors=data['actors'];need(type(actors) is list and len(actors)<=64)
    seen=set();eligible=[];unknown=False
    for a in actors:
        need(type(a) is dict and set(a)=={'id','label','present','willing','count'})
        k=ident(a['id']);need(k not in seen);seen.add(k);text(a['label'],200)
        need(type(a['present']) is bool)
        need(a['willing'] is None or type(a['willing']) is bool)
        if a['count'] is not None: integer(a['count'],0,10000)
        if not a['present'] or a['willing'] is False: continue
        if a['willing'] is None or a['count'] is None: unknown=True;continue
        eligible.append(a)
    out={'status':None,'suggestion':None,'incomplete':unknown,'committed':False,'basis':'reported-opportunities'}
    if unknown:
        out['status']='observations-incomplete';return out
    if len(eligible)<2:
        out['status']='insufficient-comparison';return out
    low=min(a['count'] for a in eligible);high=max(a['count'] for a in eligible)
    if low==high:
        out['status']='equal-reported-opportunities';return out
    # Stable input order is a caller-provided ordering, not a random draw or compulsory turn.
    a=next(a for a in eligible if a['count']==low)
    out['status']='optional-invitation';out['suggestion']={'id':a['id'],'label':a['label'],'count':a['count']};return out


def deadlines(data, *, campaign, revision, private_master=False):
    """Compare only an explicit fiction-time clock and matching units. No triggers applied."""
    envelope(data, {'clock','unit','now','deadlines'}, campaign, revision, private_master)
    clock=ident(data['clock']);unit=ident(data['unit']);now=data['now']
    if now is not None: integer(now,0,MAX_TICK)
    rows=data['deadlines'];need(type(rows) is list and len(rows)<=256)
    seen=set();result=[]
    for r in rows:
        need(type(r) is dict and set(r)=={'id','label','clock','unit','due','status'})
        k=ident(r['id']);need(k not in seen);seen.add(k);text(r['label'],200)
        c=ident(r['clock']);u=ident(r['unit']);due=r['due']
        if due is not None: integer(due,0,MAX_TICK)
        need(type(r['status']) is str and r['status'] in ('open','closed'))
        if r['status']=='closed': continue
        # Never compare clocks or convert units without a separately verified projection.
        left=due-now if c==clock and u==unit and due is not None and now is not None else None
        state='unknown' if left is None else 'reached' if left<=0 else 'future'
        result.append({'id':k,'label':r['label'],'remaining':left,'status':state})
    result.sort(key=lambda r:(r['remaining'] is None,r['remaining'] if r['remaining'] is not None else 0))
    return {'clock':clock,'unit':unit,'now':now,'deadlines':result,'committed':False,'basis':'caller-fiction-clock'}

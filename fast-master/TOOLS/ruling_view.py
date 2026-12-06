"""Read-only private projection of existing rulings. No rule verification or persistence."""
from memory_view import need, ident, text, Invalid

MAX_ROWS = 1000
MAX_CHARS = 1_000_000
KEYS = {'id','key','scope','decision','status','review','source','system','edition','profile','event'}
STATUSES = {'provisional','confirmed','superseded','open'}
REVIEWS = {'pending','resolved'}


def validate(data):
    need(type(data) is dict and set(data) == {'campaign','revision','records'})
    ident(data['campaign']); ident(data['revision'])
    rows = data['records']; need(type(rows) is list and len(rows) <= MAX_ROWS)
    seen=set(); size=0
    for r in rows:
        need(type(r) is dict and set(r)==KEYS)
        for k in ('id','key','scope','system','edition','profile','event'):
            ident(r[k])
        need(r['id'] not in seen); seen.add(r['id'])
        need(type(r['status']) is str and r['status'] in STATUSES)
        need(type(r['review']) is str and r['review'] in REVIEWS)
        need(r['status']!='open' or (r['decision']=='' and r['review']=='pending'))
        need(r['status']!='superseded' or r['review']=='resolved')
        if r['status']!='open': size += len(text(r['decision'], 2000))
        if r['source']!='': size += len(text(r['source'], 400))
        else: need(type(r['source']) is str)
        size += sum(len(r[k]) for k in ('id','key','scope','system','edition','profile','event'))
        need(size <= MAX_CHARS)
    return rows


def query(data, *, campaign, revision, system, edition, profile,
          private_master=False, key=None, scope=None, pending=False, limit=10):
    """Explicit context only. Pending queue spans scopes in the same profile.
    Caller must establish private authorized Master context; flag is not auth.
    Never selects another edition/profile, or infers global scope.
    """
    need(private_master is True)
    for x in (campaign,revision,system,edition,profile): ident(x)
    need(type(pending) is bool and type(limit) is int and 1<=limit<=50)
    if key is not None: ident(key)
    if scope is not None: ident(scope)
    if not pending: need(key is not None and scope is not None)
    rows=validate(data)
    need(data['campaign']==campaign and data['revision']==revision)
    matches=[]
    for r in rows:
        if (r['system'],r['edition'],r['profile'])!=(system,edition,profile): continue
        if key is not None and r['key']!=key: continue
        if scope is not None and r['scope']!=scope: continue
        if pending:
            if r['review']!='pending' or r['status']=='superseded': continue
        elif r['status'] not in ('provisional','confirmed'): continue
        matches.append(dict(r))
    # Multiple active entries may indicate an ambiguity. Never choose newest silently.
    # In queue mode multiple entries can simply be distinct issues.
    return {'records':matches[:limit], 'more':len(matches)>limit,
            'ambiguous':not pending and len(matches)>1}

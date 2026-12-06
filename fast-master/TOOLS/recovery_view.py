"""Private read-only impact projection, not a rollback engine or state store."""
from memory_view import need, ident, text

MAX_EVENTS = 2000
MAX_DEPS = 64


def impact(data, target, *, campaign, revision, private_master=False):
    """List transitive downstream dependencies in causal order.

    All events/dependencies and completeness are supplied by a trusted caller.
    No inferred dependencies, approval, authorization check, or commit.
    """
    need(private_master is True)
    need(type(data) is dict and set(data) == {'campaign','revision','complete','pending','events'})
    ident(campaign); ident(revision); ident(target)
    need(data['campaign']==campaign and data['revision']==revision)
    need(type(data['complete']) is bool)
    pending=data['pending']; need(pending is None or type(pending) is bool)
    rows=data['events']; need(type(rows) is list and len(rows)<=MAX_EVENTS)
    seen=set(); affected=set(); downstream=[]; selected=None
    for row in rows:
        need(type(row) is dict and set(row)=={'id','label','depends_on'})
        key=ident(row['id']); label=text(row['label'],200); need(key not in seen)
        deps=row['depends_on']; need(type(deps) is list and len(deps)<=MAX_DEPS)
        for dep in deps:
            ident(dep); need(dep in seen)
        need(len(set(deps))==len(deps))
        if key==target:
            selected={'id':key,'label':label}; affected.add(key)
        elif any(dep in affected for dep in deps):
            affected.add(key); downstream.append({'id':key,'label':label})
        seen.add(key)
    need(selected is not None)
    if pending is True: status='decision-pending'
    elif pending is None: status='decision-state-unknown'
    elif not data['complete']: status='coverage-incomplete'
    elif downstream: status='review-dependencies'
    else: status='isolated-candidate'
    return {'target':selected,'downstream':downstream,'count':len(downstream),
            'status':status,'coverage_declared_complete':data['complete'],
            'committed':False,'basis':'caller-reviewed-projection'}

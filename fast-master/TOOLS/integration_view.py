"""Read-only integration helpers; no state store, file import, map or rules engine.
Caller verifies authorization, source semantics and current authoritative references.
"""
from copy import deepcopy
from memory_view import need, ident, norm, validate, visible as row_visible


def bound(projection, campaign, revision):
    ident(campaign); ident(revision)
    rows = validate(projection)
    need((projection['campaign'], projection['revision']) == (campaign, revision))
    return rows


def private(flag):
    need(flag is True)


def names(row):
    return {norm(s) for s in [row['label'], *row['aliases']]}


def notes_preview(projection, candidates, *, campaign, revision, private_master=False):
    """Explicit, pre-reviewed extracted rows. No auto-merge or approval.
    ID and name/alias collisions are conservative hints, not identity proof.
    """
    private(private_master)
    rows = bound(projection, campaign, revision)
    need(type(candidates) is list and len(candidates) <= 100)
    validate(dict(campaign=campaign, revision=revision, records=candidates))
    by_id = {r['id']: r for r in rows}
    by_name = {}
    for r in rows:
        for n in names(r): by_name.setdefault((r['kind'], n), set()).add(r['id'])
    # Detect collisions within the incoming batch too; no implicit ordering/commit.
    incoming = {}
    for r in candidates:
        for n in names(r): incoming.setdefault((r['kind'], n), set()).add(r['id'])
    out = []
    for r in candidates:
        matches=set(); peers=set()
        for n in names(r):
            matches |= by_name.get((r['kind'], n), set())
            peers |= incoming.get((r['kind'], n), set())
        peers.discard(r['id'])
        if r['id'] in by_id: matches.add(r['id'])
        identical = (r['id'] in by_id and r == by_id[r['id']] and matches == {r['id']} and not peers)
        status = 'already-present' if identical else 'review-conflict' if matches or peers else 'new-candidate'
        out.append({'candidate':deepcopy(r),'status':status,'existing_ids':sorted(matches),'batch_ids':sorted(peers)})
    return {'records':out,'committed':False,'basis':'reviewed-extraction','revision':revision}


def recap(projection, selection, *, campaign, revision, viewer=None, private_master=False):
    """Positive selection after audience filtering, no hidden counts or metadata.
    Free-text safety still requires human review; no generated paraphrase.
    """
    need(type(private_master) is bool and not (private_master and viewer is not None))
    if viewer is not None: ident(viewer)
    need(type(selection) is list and len(selection)<=50)
    for i in selection: ident(i)
    need(len(set(selection))==len(selection))
    rows = bound(projection,campaign,revision)
    visible={r['id']:r for r in rows if row_visible(r, viewer, private_master)}
    # Missing and inaccessible selections indistinguishable; neither affects result.
    out=[]
    for i in selection:
        if i not in visible: continue
        r=visible[i]; item={k:r[k] for k in ('kind','label','text','provenance','status')}
        if private_master: item.update(id=r['id'],source=r['source'])
        out.append(item)
    return {'records':out,'review_required':True,'committed':False}


def map_gate(view, expected, *, private_master=False):
    """Only compare a map's declared binding. No target, path or action validation."""
    private(private_master)
    keys={'campaign','scene','view','revision','audience'}
    for d in (view,expected):
        need(type(d) is dict and set(d)==keys)
        for k in keys: ident(d[k])
    mismatch=[k for k in ('campaign','scene','view','revision','audience') if view[k]!=expected[k]]
    return {'status':'binding-mismatch' if mismatch else 'binding-matches',
            'mismatch':mismatch,'geometry_verified':False,'action_authorized':False,'committed':False}


DOMAINS={'core','adapter','integrita','spatial','pee','rulings','memory'}
META=('campaign','session','system','edition','profile','runtime')


def resume_gate(saved, expected, required, *, private_master=False):
    """Compare metadata projections, not checkpoint bytes or resume authorization.
    Each domain has an independently confirmed authority and revision reference.
    Pending is caller-reviewed: True/False/None, never inferred from metadata.
    """
    private(private_master)
    keys=set(META)|{'domains','pending'}
    for d in (saved,expected):
        need(type(d) is dict and set(d)==keys)
        for k in META: ident(d[k])
        need(d['pending'] is None or type(d['pending']) is bool)
        ds=d['domains'];need(type(ds) is dict and set(ds)<=DOMAINS)
        # Textual spatial state and retained legacy numerical geometry are alternatives.
        need(not {'spatial','pee'} <= set(ds))
        for val in ds.values():
            need(type(val) is dict and set(val)=={'authority','revision'})
            ident(val['authority']);ident(val['revision'])
    need(type(required) is list and len(required)<=len(DOMAINS))
    need(all(type(k) is str and k in DOMAINS for k in required))
    need(len(set(required))==len(required) and 'core' in required)
    need(not {'spatial','pee'} <= set(required))
    missing=[k for k in required if k not in saved['domains'] or k not in expected['domains']]
    mismatch=[k for k in META if saved[k]!=expected[k]]
    mismatch += [k for k in required if k not in missing and saved['domains'][k]!=expected['domains'][k]]
    if mismatch: status='binding-mismatch'
    elif missing: status='required-domain-missing'
    elif saved['pending'] is None or expected['pending'] is None: status='decision-state-unknown'
    elif saved['pending']!=expected['pending']: status='decision-state-mismatch'
    elif saved['pending']: status='decision-pending'
    else: status='metadata-match'
    return {'status':status,'missing':missing,'mismatch':mismatch,'checkpoint_verified':False,
            'advance_authorized':False,'committed':False}

# RC9.1 — optional table brief, derived from the existing projection.
# Section assignment is a caller-reviewed editorial choice, not a rules inference.
BRIEF_SECTIONS = ('decision','characters','scene','npcs','objectives','clues',
                  'locations','encounters','rules','deadlines')
MAX_BRIEF_RECORDS = 12
MAX_INLINE_CHARS = 240


def session_brief(projection, selection, *, basis, current, source_domain,
                  private_master=False):
    """Private, revision-bound reading aid for prep -> live; never a checkpoint.

    basis/current are reviewed metadata for relevant domains only (core mandatory).
    source_domain identifies the existing authority behind the record projection.
    selection is a mapping of sections to ordered stable IDs, not generated facts.
    Stale/missing bindings suppress all content. Long records are referenced, not
    truncated. Missing selected records remain explicitly missing, not invented.
    """
    private(private_master)
    need(type(source_domain) is str and source_domain in ('core','memory'))
    need(type(selection) is dict and set(selection) <= set(BRIEF_SECTIONS))
    ids = []
    for group in selection.values():
        need(type(group) is list and len(group) <= MAX_BRIEF_RECORDS)
        for key in group:
            ids.append(ident(key))
    need(len(ids) <= MAX_BRIEF_RECORDS and len(set(ids)) == len(ids))
    # Validate metadata before deriving domain names. Never force unrelated domains
    # to be loaded; caller supplies only the relevant, reviewed metadata.
    resume_gate(basis, current, ['core'], private_master=True)
    required = sorted(set(basis['domains']) | set(current['domains']) | {'core',source_domain})
    gate = resume_gate(basis, current, required, private_master=True)
    result = {'status':gate['status'], 'records':[], 'missing_ids':[],
              'missing_domains':gate['missing'], 'mismatch':gate['mismatch'],
              'pending':current['pending'], 'review_required':True,
              'checkpoint_verified':False, 'advance_authorized':False,
              'committed':False}
    # Read-only even with a known pending decision. Unknown or conflicting
    # pending metadata instead requires review before relying on the brief.
    if gate['status'] not in ('metadata-match','decision-pending'):
        return result
    rows = bound(projection, current['campaign'], current['domains'][source_domain]['revision'])
    by_id = {row['id']:row for row in rows}
    result['basis'] = deepcopy(current)
    result['source_domain'] = source_domain
    for section in BRIEF_SECTIONS:
        for key in selection.get(section, []):
            if key not in by_id:
                result['missing_ids'].append(key)
                continue
            row = by_id[key]
            entry = {k:deepcopy(row[k]) for k in ('id','kind','label','source','provenance','status')}
            entry['section'] = section
            entry['reference_only'] = len(row['text']) > MAX_INLINE_CHARS
            if not entry['reference_only']:
                entry['text'] = row['text']
            result['records'].append(entry)
    if result['missing_ids']:
        result['status'] = 'partial'
    elif not result['records']:
        result['status'] = 'empty-selection'
    else:
        result['status'] = 'ready-for-review'
    return result


def refresh_brief(projection, selection, dependencies, *, basis, current,
                  source_domain, private_master=False):
    """Selective private reuse, not a checkpoint or cross-domain transaction.

    All selected rows require caller-reviewed dependency lists. Core and the
    source domain are mandatory; mismatches there or in global context block
    all reuse. Independent changed/missing domains block only dependent rows.
    Current projection must be bound to the current source, not a saved brief.
    """
    private(private_master)
    need(type(source_domain) is str and source_domain in ('core','memory'))
    need(type(selection) is dict and set(selection) <= set(BRIEF_SECTIONS))
    ids = []
    for group in selection.values():
        need(type(group) is list and len(group) <= MAX_BRIEF_RECORDS)
        ids.extend(ident(key) for key in group)
    need(len(ids) <= MAX_BRIEF_RECORDS and len(set(ids)) == len(ids))
    need(type(dependencies) is dict and set(dependencies) == set(ids))
    for ds in dependencies.values():
        need(type(ds) is list and len(ds) <= len(DOMAINS))
        need(all(type(d) is str and d in DOMAINS for d in ds))
        need(len(set(ds)) == len(ds) and {'core',source_domain} <= set(ds))
    gate = resume_gate(basis,current,sorted({'core',source_domain}),private_master=True)
    if gate['status'] not in ('metadata-match','decision-pending'):
        return {'status':gate['status'],'records':[],'missing_ids':[],
                'withheld_ids':[],'review_required':True,'advance_authorized':False,
                'checkpoint_verified':False,'committed':False}
    # Compare dependency bindings independently; absent in either snapshot is
    # not proof of stability. Never consume an old projected record.
    blocked = {key for key,ds in dependencies.items() if any(
        d not in basis['domains'] or d not in current['domains'] or
        basis['domains'][d] != current['domains'][d] for d in ds)}
    safe = {section:[key for key in group if key not in blocked]
            for section,group in selection.items()}
    # Use current, authoritative source for the fresh reading aid only.
    result = session_brief(projection,safe,basis=current,current=current,
                           source_domain=source_domain,private_master=True)
    result['withheld_ids'] = [key for key in ids if key in blocked]
    if blocked:
        result['status'] = 'partial-review' if result['records'] else 'review-required'
    return result

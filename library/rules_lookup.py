"""Offline index verification and scoped heading retrieval. No network or rules inference."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]

def _index(root):
    p=root/'library/RULES-INDEX.json';data=json.loads(p.read_text(encoding='utf-8'))
    if data.get('format')!='RV-RULES-INDEX-1' or not isinstance(data.get('profiles'),list):raise ValueError('Incompatible index')
    entries={}
    for r in data['profiles']:
        k=r['id'];path=r['path']
        if not isinstance(k,str) or k in entries or not isinstance(path,str) or not re.fullmatch(r'adapters/[a-z0-9-]+/ADAPTER\.md',path):raise ValueError('Invalid route')
        entries[k]=r
    return entries

def lookup(profile,heading=None,*,root=ROOT,scope_confirmed=False,noncommercial_confirmed=False):
    """Return verified metadata and optionally one matching Markdown section (not external manuals)."""
    root=Path(root).resolve();rows=_index(root)
    if type(profile) is not str or profile not in rows:raise ValueError('Unknown profile; no automatic fallback')
    r=rows[profile];path=(root/r['path']).resolve()
    if not path.is_relative_to(root/'adapters'):raise ValueError('Path outside repository')
    raw=path.read_bytes()
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()!=r['git_blob']:raise ValueError('Inconsistent hash; do not use a different adapter revision')
    result={'profile':profile,'edition':r['edition'],'mode':r['mode'],'path':r['path'],'sha256':hashlib.sha256(raw).hexdigest(),'git_blob':r['git_blob'],'entry_mode':r['entry_mode'],'source_metadata':r.get('source_metadata'),'scope':'Local adapter only; no RAW or licence certification.'}
    if heading is None:return result
    if scope_confirmed is not True:raise ValueError("Confirm source and mode scope before retrieval")
    if r['mode']=='NC_SA' and noncommercial_confirmed is not True:raise ValueError("NC module: confirm authorized noncommercial use")
    if not isinstance(heading,str) or not heading.strip() or len(heading)>160:raise ValueError('Invalid heading')
    lines=raw.decode('utf-8').splitlines();heads=[];fenced=False
    for i,line in enumerate(lines):
        if line.lstrip().startswith('```') or line.lstrip().startswith('~~~'):fenced=not fenced;continue
        if fenced:continue
        m=re.match(r'^(#{1,6})\s+(.+?)\s*#*\s*$',line)
        if m:heads.append((i,len(m[1]),m[2].strip()))
    term=heading.strip().casefold();matches=[h for h in heads if term in h[2].casefold()];exact=[h for h in matches if h[2].casefold()==term];matches=exact or matches
    if len(matches)!=1:return {**result,'status':'AMBIGUOUS' if matches else 'NOT_FOUND','headings':[h[2] for h in matches[:20]],'count':len(matches)}
    start,level,title=matches[0];end=next((i for i,l,_ in heads if i>start and l<=level),len(lines));content='\n'.join(lines[start:end]);
    if len(content)>12000:return {**result,'status':'SECTION_TOO_LARGE','heading':title,'lines':[start+1,end]}
    return {**result,'status':'FOUND','heading':title,'lines':[start+1,end],'content':content}

def lookup_mechanics(profile,event,*,expected_edition,root=ROOT,scope_confirmed=False,noncommercial_confirmed=False):
    """Optional scoped retrieval of typed, original rule summaries; never resolves a roll."""
    root=Path(root).resolve()
    meta=lookup(profile,root=root)
    if scope_confirmed is not True or expected_edition!=meta['edition']:
        raise ValueError('Scope or edition not confirmed')
    if meta['mode']=='NC_SA' and noncommercial_confirmed is not True:
        raise ValueError('Noncommercial use not confirmed')
    if not isinstance(event,str) or not re.fullmatch(r'[a-z_]{1,64}',event):raise ValueError('Invalid event')
    item=_index(root)[profile].get('mechanics')
    if item is None:return {**meta,'status':'NOT_AVAILABLE','records':[]}
    expected=Path(meta['path']).with_name('MECHANICS.json')
    if not isinstance(item,dict) or set(item)!={'path','sha256'} or item['path']!=expected.as_posix():raise ValueError('Invalid mechanics path')
    p=(root/expected).resolve()
    if p.parent!=(root/Path(meta['path']).parent).resolve() or not p.is_relative_to(root/'adapters') or p.stat().st_size>100_000:raise ValueError('Incompatible archive')
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=item['sha256']:raise ValueError('Inconsistent mechanics hash')
    d=json.loads(raw)
    if set(d)!={'format','profile','edition','records'} or d['format']!='DIV-MECHANICS-1' or d['profile']!=profile or d['edition']!=expected_edition or not isinstance(d['records'],list) or len(d['records'])>100:raise ValueError('Incompatible mechanics schema')
    rows={}
    for r in d['records']:
        if not isinstance(r,dict) or set(r)!={'id','kind','events','owner','window','source','requires','rule','teach'} or not isinstance(r['id'],str) or not re.fullmatch(r'[A-Z0-9-]{1,32}',r['id']) or r['id'] in rows:raise ValueError('Incompatible record')
        if r['kind'] not in ('SRD_SUMMARY','PRODUCT_GUIDANCE') or not all(isinstance(r[k],str) and 0<len(r[k])<=4000 for k in ('owner','window','source','rule')) or not isinstance(r['teach'],str) or len(r['teach'])>4000:raise ValueError('Incompatible record')
        if not all(isinstance(r[k],list) and len(r[k])<=32 and all(isinstance(x,str) for x in r[k]) and len(set(r[k]))==len(r[k]) for k in ('events','requires')):raise ValueError('Incompatible references')
        if r['kind']=='SRD_SUMMARY' and not r['source'].startswith('https://bladesinthedark.com/'):raise ValueError('Source not permitted in pilot')
        if r['kind']=='PRODUCT_GUIDANCE' and r['source']!='core/CORE.md':raise ValueError('Product source not permitted')
        rows[r['id']]=r
    if any(not set(r['requires'])<=set(rows) for r in rows.values()):raise ValueError('Missing reference')
    todo=[r['id'] for r in rows.values() if event in r['events']];found=set()
    while todo:
        k=todo.pop()
        if k not in found:found.add(k);todo.extend(rows[k]['requires'])
    return {**meta,'status':'FOUND' if found else 'NOT_FOUND','records':[r for k,r in rows.items() if k in found]}


def review_blades_window(event,context,*,expected_edition,scope_confirmed=False,root=ROOT):
    """Review caller-verified context. Advisory only: never authorizes or applies a change."""
    info=lookup_mechanics('blades-in-the-dark',event,expected_edition=expected_edition,scope_confirmed=scope_confirmed,root=root)
    if not isinstance(context,dict):raise ValueError('Invalid context')
    status='REVIEW_REQUIRED'; reasons=[]
    if info['status']!='FOUND':status='NOT_FOUND'
    elif event=='score_obstacle':
        # Missing evidence is not evidence that the player understands. This is
        # an advisory result, never a new mandatory question or pre-gate action.
        phase=context.get('phase'); relevant=context.get('relevant')
        beginner=context.get('beginner'); taught=context.get('taught'); needs_help=context.get('needs_help',False)
        if type(needs_help) is not bool:
            status='REVIEW_REQUIRED'; reasons.append('Verify the explicitly expressed need for help')
        elif phase not in ('score','downtime','free_play','engagement') or type(relevant) is not bool:
            status='REVIEW_REQUIRED'; reasons.append('Verify phase and relevance from available data')
        elif phase!='score' or not relevant:
            status='NO_AUTOMATIC_PROMPT'
        elif needs_help:
            status='OFFER_HELP'
        elif type(beginner) is not bool or type(taught) is not bool:
            status='REVIEW_REQUIRED'; reasons.append('Verify available teaching evidence; do not assume competence')
        else:
            status='OFFER_HELP' if beginner and not taught else 'NO_AUTOMATIC_PROMPT'
    elif event=='flashback_requested':
        if context.get('contradicts_established') is not False:reasons.append('Verify no contradiction of established facts')
        if context.get('cost_confirmed') is not True:reasons.append('GM determines cost and feasibility before choice')
        if context.get('player_consented') is not True:reasons.append('Wait for the player decision')
        status='STOP' if reasons else 'REVIEW_WITH_ADAPTER'
    elif event=='action_roll_pending':
        if not all(context.get(k) is True for k in ('goal_confirmed','action_confirmed','position_confirmed','effect_confirmed','pool_confirmed')):reasons.append('Complete the action window')
        if any(type(context.get(k)) is not bool for k in ('push_bonus','devils_bargain_bonus')):reasons.append('Verify bonuses')
        elif context['push_bonus'] and context['devils_bargain_bonus']:reasons.append('Incompatible ordinary bonuses')
        if context.get('dice_source_confirmed') is not True:reasons.append('Agree on an actual random source')
        status='STOP' if reasons else 'REVIEW_WITH_ADAPTER'
    elif event=='resistance_pending':
        if context.get('already_resisted') is not False:reasons.append('Verify the consequence has not already been resisted')
        if context.get('consequence_confirmed') is not True or context.get('gm_adjudicated') is not True:reasons.append('Verify consequence and GM adjudication')
        if context.get('player_consented') is not True or context.get('dice_source_confirmed') is not True:reasons.append('Wait for choice and roll source')
        status='STOP' if reasons else 'REVIEW_WITH_ADAPTER'
    return {'status':status,'reasons':reasons,'records':info['records'],'applied':False,'roll_generated':False}

# CP33: optional scoped metadata; imports happen only on explicit post-gate calls.
def lookup_calculator(profile, *, expected_edition, gate_passed=False, scope_confirmed=False, root=ROOT):
    if __package__:
        from .route_preflight import lookup_calculator as scoped
    else:
        from route_preflight import lookup_calculator as scoped
    return scoped(profile, expected_edition=expected_edition, gate_passed=gate_passed, scope_confirmed=scope_confirmed, root=root)

def lookup_bibliography(profile, *, trigger, expected_edition, gate_passed=False, scope_confirmed=False, root=ROOT):
    if __package__:
        from .route_preflight import lookup_bibliography as scoped
    else:
        from route_preflight import lookup_bibliography as scoped
    return scoped(profile, trigger=trigger, expected_edition=expected_edition, gate_passed=gate_passed, scope_confirmed=scope_confirmed, root=root)

def lookup_generic_calculator(tool, *, gate_passed=False, scope_confirmed=False, root=ROOT):
    if __package__:
        from .route_preflight import lookup_generic_calculator as scoped
    else:
        from route_preflight import lookup_generic_calculator as scoped
    return scoped(tool, gate_passed=gate_passed, scope_confirmed=scope_confirmed, root=root)

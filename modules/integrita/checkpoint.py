"""Private, opt-in checkpoint files for the existing Journal; not a new ledger.
Checksums detect corruption, not authenticity. Use only a trusted directory and context.
No automatic cloud saving, live Journal rotation, or player-visible export.
"""
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from engine import Journal, canonical, digest, require, neutral_id, MAX_EVENTS, MAX_SNAPSHOT_BYTES

MAX_FILE=MAX_SNAPSHOT_BYTES+100_000
MAX_CHAIN=32
MAX_CHAIN_BYTES=64_000_000


def _pairs(pairs):
    out={}
    for key,value in pairs:
        require(key not in out,'duplicate key')
        out[key]=value
    return out


def _id(value):
    require(isinstance(value,str) and re.fullmatch(r'[0-9a-f]{64}',value) is not None,'invalid checkpoint ID')
    return value


def _directory(directory):
    path=Path(directory)
    require(path.is_dir() and not path.is_symlink(),'an existing private directory is required')
    return path.resolve()


def _context(context,snapshot,*,validate_refs=True):
    require(type(context) is dict and set(context)=={'campaign','system','edition','scene','location','fiction_time','pending','notes'},'incompatible context')
    initial=snapshot['data']['initial']
    require(context['campaign']==initial['campaign'] and context['system']==initial['system'],'different campaign or system')
    for k in ('campaign','system','edition','scene','location','fiction_time','notes'):
        require(type(context[k]) is str and len(context[k])<=32000 and (k=='notes' or bool(context[k].strip())),'invalid context')
    p=context['pending']
    legacy={'action_id','phase','owner','decision'}
    extended=legacy|{'actor','roll_id','commit_event_id','commit_fingerprint'}
    require(p is None or type(p) is dict and set(p) in (legacy,extended) and all(type(p[k]) is str and 0<len(p[k])<=4000 for k in legacy),'incompatible pending action')
    if validate_refs and p is not None and set(p)==extended:
        _pending_review(Journal.restore(snapshot),p)
    require(len(canonical(context))<=64000,'context too large')
    return context


def _pending_review(j,p):
    """Private consistency check on a verified Journal. No roll, debit or commit."""
    if p is None:return 'NO_PENDING'
    if 'actor' not in p:return 'LEGACY_REVIEW_REQUIRED'
    require(neutral_id(p['action_id']) and p['phase'] in ('choice','roll','resolution','commit')
            and isinstance(p['actor'],str) and p['actor'] in j._state['actors']
            and j._state['actors'][p['actor']]['owner']==p['owner'],'incompatible pending window')
    rid,eid,fp=p['roll_id'],p['commit_event_id'],p['commit_fingerprint']
    require(rid is None or neutral_id(rid),'invalid roll reference')
    require((eid is None and fp is None) or (neutral_id(eid) and isinstance(fp,str) and re.fullmatch(r'[0-9a-f]{64}',fp) is not None),'invalid event reference')
    require((p['phase']=='commit')==(eid is not None),'incompatible phase or event')
    require(p['phase']!='choice' or rid is None,'roll in wrong phase')
    require(p['phase']!='roll' or rid is not None,'roll ID required')
    roll=j._state['rolls'].get(rid) if rid is not None else None
    require(roll is None or roll['actor']==p['actor'],'roll of another actor')
    require(p['phase'] not in ('resolution','commit') or rid is None or roll is not None,'unrecorded roll')
    if eid is not None and eid in j._receipts:
        require(j._receipts[eid][0]==fp,'conflicting pending event')
        historical=j._events[j._receipts[eid][1]-1]
        require(historical['id']==eid and digest(historical)==fp and all(c['op']!='roll' for c in historical['changes']),'conflicting pending event')
        return 'EVENT_ALREADY_COMMITTED'
    if p['phase']=='roll' and roll is not None:return 'ROLL_ALREADY_RECORDED'
    return 'REVIEW_'+p['phase'].upper()


def _snapshot(s):
    require(type(s) is dict and type(s.get('data')) is dict and s['data'].get('schema')==2,'verified Journal schema 2 required')
    return Journal.restore(s).snapshot()


def _read(directory,cid):
    path=directory/('checkpoint_'+_id(cid)+'.json')
    flags=os.O_RDONLY | getattr(os,'O_NOFOLLOW',0) | getattr(os,'O_NONBLOCK',0)
    require(not path.is_symlink(),'symlink not allowed')
    with os.fdopen(os.open(path,flags),'rb') as f:
        st=os.fstat(f.fileno());require(stat.S_ISREG(st.st_mode) and st.st_size<=MAX_FILE,'invalid file')
        raw=f.read(MAX_FILE+1)
    require(len(raw)<=MAX_FILE,'file too large')
    envelope=json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda _: (_ for _ in ()).throw(ValueError('invalid number')))
    require(type(envelope) is dict and set(envelope)=={'id','body'} and envelope['id']==cid and digest(envelope['body'])==cid,'altered checkpoint')
    b=envelope['body'];require(type(b) is dict and set(b)=={'format','kind','parent','context','target_checksum','payload'} and b['format']=='DIV-CHECKPOINT-1' and b['kind'] in ('FULL','PATCH'),'incompatible format')
    if b['parent'] is not None:_id(b['parent'])
    _id(b['target_checksum'])
    return b,len(raw)


def _same_context(a,b):
    require(all(a[k]==b[k] for k in ('campaign','system','edition')),'identity or edition changed')


def load_checkpoint(directory,checkpoint_id,*,authorized=False,expected_campaign=None,expected_system=None,expected_edition=None,expected_revision_lock=None):
    """Replay from the closest full save. A full save does not certify earlier history."""
    require(authorized is True,'private authorization required'); directory=_directory(directory)
    current=_id(checkpoint_id);chain=[];seen=set();total=0
    while True:
        require(current not in seen and len(chain)<MAX_CHAIN,'chain too long or cyclic');seen.add(current)
        body,n=_read(directory,current);total+=n;require(total<=MAX_CHAIN_BYTES,'chain too large');chain.append(body)
        if body['kind']=='FULL':break
        require(body['parent'] is not None,'patch missing predecessor');current=body['parent']
    s=None;previous=None
    for b in reversed(chain):
        if b['kind']=='FULL':s=_snapshot(b['payload'])
        else:
            # Validate the patch context before indexing it; even a recomputed
            # checksum cannot make an incomplete or ill-typed context valid.
            _same_context(previous,_context(b['context'],s,validate_refs=False));p=b['payload'];require(type(p) is dict and set(p)=={'base_checksum','base_revision','events'},'incompatible patch')
            require(p['base_checksum']==s['checksum'] and type(p['base_revision']) is int and p['base_revision']==len(s['data']['events']) and type(p['events']) is list,'incompatible patch base')
            data={**s['data'],'events':s['data']['events']+p['events']};require(len(data['events'])<=MAX_EVENTS,'Journal limit')
            s=_snapshot({'data':data,'checksum':digest(data)})
        require(s['checksum']==b['target_checksum'],'inconsistent final checksum')
        previous=_context(b['context'],s)
    for k,v in [('campaign',expected_campaign),('system',expected_system),('edition',expected_edition)]:
        require(v is None or previous[k]==v,'incompatible expected identity')
    require(expected_revision_lock is None or (type(expected_revision_lock) is str and re.fullmatch(r'[0-9a-f]{40}',expected_revision_lock) is not None and s['data']['initial']['revision_lock']==expected_revision_lock),'incompatible or unverified expected revision')
    return {'status':'VERIFIED_LOCAL','checkpoint_id':checkpoint_id,'snapshot':s,'context':previous,'verified_chain_length':len(chain),'earlier_history_verified':False}


def write_checkpoint(directory,snapshot,context,*,parent_id=None,full=False,authorized=False):
    """Publish a local immutable file only after validation; no automatic active pointer."""
    require(authorized is True,'private authorization required');require(type(full) is bool)
    directory=_directory(directory);s=_snapshot(snapshot);context=_context(context,s)
    kind='FULL' if full or parent_id is None else 'PATCH';payload=s
    if parent_id is not None:
        old=load_checkpoint(directory,parent_id,authorized=True);_same_context(old['context'],context);o=old['snapshot']
        a,b=o['data'],s['data'];require(a['initial']==b['initial'] and a['events']==b['events'][:len(a['events'])],'history modified or regressed')
        if kind=='PATCH':
            require(old['verified_chain_length']<MAX_CHAIN,'full consolidation required')
            payload={'base_checksum':o['checksum'],'base_revision':len(a['events']),'events':b['events'][len(a['events']):]}
    body={'format':'DIV-CHECKPOINT-1','kind':kind,'parent':parent_id,'context':context,'target_checksum':s['checksum'],'payload':payload}
    cid=digest(body);raw=canonical({'id':cid,'body':body});require(len(raw)<=MAX_FILE,'checkpoint too large');path=directory/('checkpoint_'+cid+'.json')
    created=False;temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=directory,prefix='.pending_',delete=False) as f:
            temp=Path(f.name);f.write(raw);f.flush();os.fsync(f.fileno())
        try:os.link(temp,path);created=True
        except FileExistsError:pass # identical ID only accepted after full readback
        verified=load_checkpoint(directory,cid,authorized=True,expected_campaign=context['campaign'],expected_system=context['system'],expected_edition=context['edition'],expected_revision_lock=s['data']['initial']['revision_lock'])
        require(verified['snapshot']==s and verified['context']==context,'inconsistent readback')
        return {'status':'VERIFIED_LOCAL','checkpoint_id':cid,'kind':kind,'created':created,'verified_chain_length':verified['verified_chain_length']}
    except Exception:
        # Never erase a predecessor or an existing file belonging to a different writer.
        if created:path.unlink(missing_ok=True)
        raise
    finally:
        if temp is not None:temp.unlink(missing_ok=True)

def review_resume(directory,checkpoint_id,*,expected_campaign,expected_system,expected_edition,
                  expected_revision_lock=None,working_snapshot=None,working_context=None,authorized=False):
    """Private, on-demand comparison. Never restores over a working head.
    A caller may lack any evidence of progress after the last verified file.
    """
    require(authorized is True and all(isinstance(v,str) and v.strip() for v in
            (expected_campaign,expected_system,expected_edition)), 'identity required')
    saved=load_checkpoint(directory,checkpoint_id,authorized=True,expected_campaign=expected_campaign,
                          expected_system=expected_system,expected_edition=expected_edition,
                          expected_revision_lock=expected_revision_lock)
    s,c=saved['snapshot'],saved['context']
    status='WORKING_HEAD_UNKNOWN'
    require((working_snapshot is None)==(working_context is None),'testa di lavoro incompleta')
    if working_snapshot is not None:
        w=_snapshot(working_snapshot);wc=_context(working_context,w);_same_context(c,wc)
        a,b=s['data'],w['data']
        if a['initial']!=b['initial'] or a['events']!=b['events'][:len(a['events'])]:status='CONFLICT'
        elif len(b['events'])>len(a['events']):status='UNSAVED_EVENTS'
        elif wc!=c:status='UNSAVED_CONTEXT'
        else:status='VERIFIED_MATCH'
    # Inspect the saved window only; do not propose a resume from it when the live head differs.
    return {'status':status,'checkpoint_id':checkpoint_id,'pending_status':_pending_review(Journal.restore(s),c['pending']),
            'saved_revision':len(s['data']['events']),'automatic_resume':False}

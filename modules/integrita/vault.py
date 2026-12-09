"""Private, explicitly requested read-only campaign review. No execution of notes."""
from engine import Journal,require,neutral_id,digest,canonical,MAX_ENTRIES,word
import copy,json,zlib
from engine import MAX_SNAPSHOT_BYTES


def audit(snapshot, *, authorized=False, expected_system=None, expected_revision_lock=None):
    require(authorized is True,'authorized private GM review required')
    j=Journal.restore(snapshot,expected_system=expected_system,expected_revision_lock=expected_revision_lock)
    s=j._state; findings=[]; seen={}; changes=0
    for e in j._events:
        for c in e['changes']:
            if c['op']=='fact':
                k=c['key'];prev=seen.get(k,j._initial['facts'].get(k));v={'text':c['text'],'audience':c['audience']}
                if prev and prev['text']!=v['text'] and e['kind']!='correction':findings.append({'kind':'fact_text_change_review','fact':k,'event':e['id']})
                seen[k]=v
            changes+=1
    for actor,ids in s['knowledge'].items():
        owner=s['actors'][actor]['owner']
        for k in ids:
            a=s['facts'][k]['audience']
            if '*' not in a and owner not in a:findings.append({'kind':'knowledge_audience_review','actor':actor,'fact':k})
    return {'campaign':s['campaign'],'system':s['system'],'revision':j.revision,'lock':s['revision_lock'],'snapshot_checksum':snapshot['checksum'],'counts':{'actors':len(s['actors']),'facts':len(s['facts']),'threads':len(s['threads']),'events':j.revision,'changes':changes,'rolls':len(s['rolls'])},'due':j.due(authorized=True),'findings':findings,'scope':'Private GM scope; internal integrity and review findings, not authenticity or narrative truth.'}


def notes_proposals(notes, *, authorized=False):
    require(authorized is True,'authorized note import required')
    require(isinstance(notes,list) and len(notes)<=MAX_ENTRIES)
    out=[];seen=set()
    for row in notes:
        require(isinstance(row,dict) and set(row)=={'id','text','source'} and neutral_id(row['id']) and row['id'] not in seen and word(row['source']))
        require(isinstance(row['text'],str) and 0<len(row['text'])<=8192 and row['text'].strip())
        seen.add(row['id']);out.append({**copy.deepcopy(row),'certainty':'CANDIDATE','audience':[]})
    require(len(canonical(out))<=1_000_000,'notes too large')
    return {'format':'DIV-NOTES-PROPOSALS-1','proposals':out,'digest':digest(out),'mutated':False}


def pack(snapshot, *, authorized=False):
    """Compress exact private snapshot; do not rotate or discard event IDs."""
    require(authorized is True,'authorized private archive required')
    Journal.restore(snapshot)
    raw=canonical(snapshot);require(len(raw)<=MAX_SNAPSHOT_BYTES+1024)
    return zlib.compress(raw,level=6)


def unpack(blob, *, authorized=False, expected_system=None, expected_revision_lock=None):
    require(authorized is True,'authorized private archive required')
    require(type(blob) is bytes and 0<len(blob)<=MAX_SNAPSHOT_BYTES+65536,'archive out of bounds')
    dec=zlib.decompressobj()
    try:raw=dec.decompress(blob,MAX_SNAPSHOT_BYTES+1025)
    except zlib.error as exc:raise ValueError('invalid archive') from exc
    require(len(raw)<=MAX_SNAPSHOT_BYTES+1024 and dec.eof and not dec.unconsumed_tail and not dec.unused_data,'truncated, concatenated or oversized archive')
    def strict(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,'duplicate key');d[k]=v
        return d
    try:s=json.loads(raw,object_pairs_hook=strict,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite number')))
    except (ValueError,RecursionError,UnicodeError) as exc:raise ValueError('invalid private JSON') from exc
    return Journal.restore(s,expected_system=expected_system,expected_revision_lock=expected_revision_lock)

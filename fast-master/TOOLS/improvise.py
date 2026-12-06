"""Bounded, original proposal selector. No network, state writes or rule engine.
Only pass context and exclusion labels already safe for the intended audience.
"""
import json
import random
from pathlib import Path
from memory_view import Invalid, need, norm, text, ident

KINDS=frozenset(('name','npc','shop','goods','event','rumor','reward','consequence'))
SETTINGS=frozenset(('fantasy','modern','science-fiction','generic'))
TONES=frozenset(('neutral','light','tense'))
FEATURES=frozenset(('market','travel','settlement','authority','workshop','weather','supplies','contact','negotiation','delay','damage','water','transport','shelter'))
CATALOG=Path(__file__).resolve().with_name('improvise_catalog.json')

def integer(v,lo,hi):
    need(type(v) is int and lo<=v<=hi)
    return v

def choices(v,allowed,limit):
    need(type(v) is list and len(v)<=limit)
    need(all(type(x) is str and x in allowed for x in v))
    need(len(v)==len(set(v)))
    return set(v)

def labels(v):
    need(type(v) is list and len(v)<=1000)
    return {norm(text(x,160)) for x in v}

def validate_catalog(rows):
    need(type(rows) is list and 0<len(rows)<=500)
    seen=set()
    for r in rows:
        need(type(r) is dict and set(r)=={'id','kind','setting','tones','requires','label','detail'})
        k=ident(r['id']);need(k not in seen);seen.add(k)
        need(type(r['kind']) is str and r['kind'] in KINDS)
        need(type(r['setting']) is str and r['setting'] in SETTINGS)
        need(bool(choices(r['tones'],TONES,3)))
        choices(r['requires'],FEATURES,len(FEATURES))
        text(r['label'],160);text(r['detail'],500)
    return rows

def unique_object(pairs):
    result={}
    for key,value in pairs:
        need(key not in result)
        result[key]=value
    return result

def load_catalog():
    try:
        with CATALOG.open('rb') as f: raw=f.read(256001)
        need(len(raw)<=256000)
        return validate_catalog(json.loads(raw.decode('utf-8'),object_pairs_hook=unique_object))
    except (OSError,ValueError,UnicodeError,RecursionError):
        raise Invalid('Catalogo non disponibile o non valido') from None

def propose(request):
    """Return original candidates only. Context tags are caller-confirmed, not inferred.
    Count shortfall is explicit; never widen constraints automatically.
    Seed selects ideas reproducibly, not game dice or a random encounter roll.
    """
    need(type(request) is dict and set(request)=={'kind','setting','tone','features','used_labels','exclude_labels','count','seed'})
    k,s,t=request['kind'],request['setting'],request['tone']
    need(type(k) is str and k in KINDS and type(s) is str and s in SETTINGS and type(t) is str and t in TONES)
    features=choices(request['features'],FEATURES,len(FEATURES))
    excluded=labels(request['used_labels'])|labels(request['exclude_labels'])
    count=integer(request['count'],1,10);seed=integer(request['seed'],0,2**64-1)
    rows=load_catalog()
    pool=[r for r in rows if r['kind']==k and r['setting'] in (s,'generic') and t in r['tones'] and set(r['requires'])<=features and norm(r['label']) not in excluded]
    # Prefer the exact setting, then generic. Stable ID order before seeded shuffle.
    rng=random.Random(seed); out=[]; seen=set(excluded)
    tiers=[s] if s=='generic' else [s,'generic']
    for tier in tiers:
        group=sorted((r for r in pool if r['setting']==tier),key=lambda r:r['id']);rng.shuffle(group)
        for r in group:
            if len(out)==count:break
            key=norm(r['label'])
            if key in seen:continue
            seen.add(key)
            item={'label':r['label'],'status':'proposal'}
            if k!='name':item['detail']=r['detail']
            if k=='rumor':item['truth']='undetermined'
            out.append(item)
    return {'kind':k,'proposals':out,'requested':count,'shortfall':count-len(out),'method':'seeded-catalog-selection','committed':False}

def quote(unit_price,quantity,currency):
    """Arithmetic only, with an explicit caller-supplied unit price and currency.
    Integer minor units; no conversion, discount, stock change or purchase.
    """
    p=integer(unit_price,0,10**9);q=integer(quantity,1,10**6)
    text(currency,40);need(not any(c in '\n\t\u2028\u2029' for c in currency))
    return {'unit_price':p,'quantity':q,'currency':currency,'total':p*q,'committed':False,'basis':'caller-supplied'}


def draw_encounter(request, candidates):
    """Select one caller-reviewed proposal, never a game outcome or a balance calculation.

    All candidate text must already be authorized for the recipient. The caller
    supplies the contextual difficulty estimate, not a calibrated probability.
    No widening of constraints; no writes, execution of embedded text or canon changes.
    """
    need(type(request) is dict and set(request)=={'scene','difficulty','tension','allow_combat','features','excluded_ids','seed'})
    scene=ident(request['scene']);difficulty=request['difficulty']
    need(type(difficulty) is str and difficulty in ('easy','medium','hard'))
    tension=integer(request['tension'],0,4);seed=integer(request['seed'],0,2**64-1)
    need(type(request['allow_combat']) is bool)
    def ids(values,cap):
        need(type(values) is list and len(values)<=cap)
        out=[ident(v) for v in values];need(len(set(out))==len(out));return set(out)
    features=ids(request['features'],100);excluded=ids(request['excluded_ids'],500)
    need(type(candidates) is list and len(candidates)<=500)
    pool=[];seen=set();excluded_flash=set()
    for row in candidates:
        need(type(row) is dict and set(row)=={'id','scene','difficulty','kind','combat','tension_min','tension_max','requires','flash','detail'})
        k=ident(row['id']);need(k not in seen);seen.add(k)
        sc=ident(row['scene']);d=row['difficulty'];kind=row['kind']
        need(type(d) is str and d in ('easy','medium','hard'))
        need(type(kind) is str and kind in ('social','investigation','environment','logistics','combat','other'))
        need(type(row['combat']) is bool and (kind!='combat' or row['combat']))
        low=integer(row['tension_min'],0,4);high=integer(row['tension_max'],low,4)
        req=ids(row['requires'],100)
        flash=text(row['flash'],500);detail=text(row['detail'],2000)
        need(len(flash.split())<=30)
        if sc==scene and k in excluded:
            excluded_flash.add(norm(flash))
        if sc==scene and d==difficulty and low<=tension<=high and (request['allow_combat'] or not row['combat']) and req<=features and k not in excluded:
            pool.append((k,kind,flash))
    result={'status':'no_match','difficulty':difficulty,'basis':'caller-reviewed-estimate','committed':False,'method':'seeded-candidate-selection','proposal':None}
    # One visible Flash per distinct normalized text in this scene. Stable ID
    # representative prevents duplicate wording from increasing selection weight.
    distinct={}
    for item in sorted(pool):
        key=norm(item[2])
        if key not in excluded_flash:
            distinct.setdefault(key,item)
    if distinct:
        k,kind,flash=random.Random(seed).choice(list(distinct.values()))
        # Detail stays deferred; selecting a candidate does not expand it.
        result.update(status='proposal',proposal={'id':k,'kind':kind,'flash':flash})
    return result

"""Master-authored key placement/dependency check; no RAW inventory assumption."""
from .spatial import features

def plan(s,start,inventory=()):
    f=s.get('features',{});keys=f.get('key_locations',{});bind=f.get('key_bindings',{});held=set(inventory);seen={start};changed=True
    while changed:
        old=(len(seen),len(held))
        held.update(k for k,r in keys.items() if r in seen)
        for d_id,d in s['doors'].items():
            if d_id in f.get('closed',[]):continue
            if d['locked'] and (d_id not in bind or bind[d_id] not in held):continue
            if d['a'] in seen:seen.add(d['b'])
            if d['b'] in seen:seen.add(d['a'])
        changed=old!=(len(seen),len(held))
    return {'reachable':sorted(seen),'keys':sorted(held),'unreachable':sorted(set(s['rooms'])-seen)}

def mutate(s,op,a):
    f=features(s);bind=f.setdefault('key_bindings',{});loc=f.setdefault('key_locations',{});inv=f.setdefault('group_keys',{});key=a['key']
    if not isinstance(key,str) or not key:raise ValueError('chiave')
    if op=='key_bind':
        d=a['door'];r=a['room']
        if d not in s['doors'] or not s['doors'][d]['locked'] or r not in s['rooms'] or d in bind or key in loc:raise ValueError('vincolo')
        bind[d]=key;loc[key]=r
        if a.get('require_solvable',True) and r not in plan(s,'R0')['reachable']:raise ValueError('chiave irraggiungibile')
        return {'door':d,'key':key}
    group=a['group'];g=s['groups'][group];held=inv.setdefault(group,[])
    if a.get('authorized') is not True:raise ValueError('azione non autorizzata')
    if op=='key_acquire':
        if loc.get(key)!=g['room'] or any(key in v for v in inv.values()):raise ValueError('chiave non disponibile')
        held.append(key);return {'key':key}
    did=a['door'];d=s['doors'][did]
    if bind.get(did)!=key or key not in held or did not in g['known_doors'] or g['room'] not in (d['a'],d['b']):raise ValueError('sblocco non valido')
    d['locked']=False;g['door_observations'][did]=False;return {'door':did}

def query(s,name,a):
    if a.get('master') is not True:raise ValueError('solo Master')
    start=a.get('start','R0')
    if start not in s['rooms']:raise ValueError('origine')
    return plan(s,start)

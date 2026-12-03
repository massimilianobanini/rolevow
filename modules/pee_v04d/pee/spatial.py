"""Small shared spatial primitives; imported only by spatial extensions."""
def point(v):
    if not isinstance(v,(tuple,list)) or len(v)!=3 or any(type(x) is not int for x in v): raise ValueError('coordinate intere x,y,z')
    if any(abs(x)>10000 for x in v): raise ValueError('coordinate fuori limite')
    return tuple(v)

def features(s): return s.setdefault('features',{})

def footprint(s,r):
    return set(map(tuple,s.get('features',{}).get('shapes',{}).get(r,[s['rooms'][r]['slot']])))

def occupancy(s):
    out={}
    for r in s['rooms']:
        for p in footprint(s,r):
            if p in out: raise ValueError('collisione')
            out[p]=r
    return out

def adjacent(a,b): return sum(abs(x-y) for x,y in zip(a,b))==1

def edge(s,a,b,*,vertical=False,allowed_doors=None,observations=None,occ=None):
    if not adjacent(a,b) or (not vertical and a[2]!=b[2]): return False
    occ=occupancy(s) if occ is None else occ; ra,rb=occ.get(a),occ.get(b)
    if ra is None or rb is None: return False
    if ra==rb:return True
    f=s.get('features',{}); portals=f.get('portals',{})
    for did,d in s['doors'].items():
        if {d['a'],d['b']}!={ra,rb} or (allowed_doors is not None and did not in allowed_doors):continue
        if observations is None:
            if d['locked'] or did in f.get('closed',[]):continue
        elif observations.get(did,True):continue
        # A door has one specific aperture, not every shared wall.
        endpoints=portals.get(did,[s['rooms'][d['a']]['slot'],s['rooms'][d['b']]['slot']])
        if {tuple(p) for p in endpoints}=={a,b}: return True
    return False

def new_room(s,p,kind):
    if not isinstance(kind,str) or not kind.strip():raise ValueError('categoria')
    if p in occupancy(s):raise ValueError('collisione')
    rid=f"R{len(s['rooms'])}";s['rooms'][rid]={'slot':list(p),'kind':kind};return rid

def new_door(s,a,b,pa,pb,locked=False,secret=False):
    if type(locked) is not bool or type(secret) is not bool:raise ValueError('flag')
    if a==b or not adjacent(pa,pb) or pa not in footprint(s,a) or pb not in footprint(s,b):raise ValueError('portale')
    if any({d['a'],d['b']}=={a,b} for d in s['doors'].values()):raise ValueError('connessione duplicata')
    did=f"D{len(s['doors'])}";s['doors'][did]={'a':a,'b':b,'locked':locked,'secret':secret}
    features(s).setdefault('portals',{})[did]=[list(pa),list(pb)];return did

def known(s,group):return set(s['groups'][group]['known_rooms'])

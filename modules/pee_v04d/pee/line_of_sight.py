"""Conservative grid ray: corner ties require both orthogonal routes clear."""
from fractions import Fraction
from .spatial import point,edge,occupancy,features,known

def ray(s,start,end,*,allowed=None,allowed_doors=None):
    p=point(start);q=point(end);occ=occupancy(s)
    if p[2]!=q[2] or p not in occ or q not in occ:return False
    if max(abs(p[0]-q[0]),abs(p[1]-q[1]))>512:raise ValueError('raggio massimo 512 celle')
    if allowed is not None and (occ[p] not in allowed or occ[q] not in allowed):return False
    def ok(a,b):
        return (allowed is None or occ.get(b) in allowed) and edge(s,a,b,allowed_doors=allowed_doors,occ=occ)
    dx=q[0]-p[0];dy=q[1]-p[1];sx=(dx>0)-(dx<0);sy=(dy>0)-(dy<0)
    tx=Fraction(1,2*abs(dx)) if dx else None;ty=Fraction(1,2*abs(dy)) if dy else None
    stepx=Fraction(1,abs(dx)) if dx else None;stepy=Fraction(1,abs(dy)) if dy else None
    while p!=q:
        x,y,z=p
        if ty is None or (tx is not None and tx<ty):
            b=(x+sx,y,z)
            if not ok(p,b):return False
            p=b;tx+=stepx
        elif tx is None or ty<tx:
            b=(x,y+sy,z)
            if not ok(p,b):return False
            p=b;ty+=stepy
        else:
            a=(x+sx,y,z);b=(x,y+sy,z);c=(x+sx,y+sy,z)
            if not (ok(p,a) and ok(p,b) and ok(a,c) and ok(b,c)):return False
            p=c;tx+=stepx;ty+=stepy
    return True

def mutate(s,op,a):
    did=a['door'];d=s['doors'][did];g=s['groups'][a['group']]
    if did not in g['known_doors'] or g['room'] not in (d['a'],d['b']) or a.get('authorized') is not True:raise ValueError('porta non autorizzata')
    if type(a['closed']) is not bool:raise ValueError('flag')
    closed=features(s).setdefault('closed',[])
    if a['closed'] and did not in closed:closed.append(did)
    if not a['closed'] and did in closed:closed.remove(did)
    g.setdefault('closed_observations',{})[did]=a['closed']
    return {'door':did,'closed':a['closed']}

def query(s,name,a):
    # Player query is anchored at current room, never a remote fog-of-war oracle.
    g=s['groups'][a['group']]; start=point(s['rooms'][g['room']]['slot']); end=point(a['target'])
    return ray(s,start,end,allowed=known(s,a['group']),allowed_doors=set(g['known_doors']))

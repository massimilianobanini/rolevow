"""Precise observer queries; geometry only, not automatic discovery or RAW senses."""
from .positions import eye,key
from .spatial import point,known,occupancy
from .line_of_sight import ray

def query(s,name,a):
    g=a['group'];sg=s['groups'][g];ids=known(s,g);doors=set(sg['known_doors']);q=point(a['target']);start=eye(s,g);occ=occupancy(s)
    if occ.get(q) not in ids or not ray(s,start,q,allowed=ids,allowed_doors=doors):return False if name=='los' else None
    if name=='los':return True
    total=0
    for light in s.get('features',{}).get('lights',{}).values():
        p=tuple(light['at']);r=light['radius'];d=abs(p[0]-q[0])+abs(p[1]-q[1])
        if occ.get(p) in ids and p[2]==q[2] and d<=r and ray(s,p,q,allowed=ids,allowed_doors=doors):total+=light['power']*(r+1-d)//(r+1)
    return total

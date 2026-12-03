"""Advisory known-cell sphere/cylinder/cone/line; not targeting or damage."""
from math import dist,sqrt
from .grid_profiles import center
from .spatial import point

def preview(v,a):
    p=point(a['origin']);known={tuple(c['at']):c['z'] for c in v['cells']}
    if p not in known:raise ValueError('origine ignota')
    shape=a['shape'];r=a['radius_m'];
    if type(r) not in (int,float) or not 0<r<=1000 or shape not in ('sphere','cylinder','cube','cone','line'):raise ValueError('area')
    x,y=center(v['grid'],p);z=known[p]/1000;direction=a.get('direction',[1,0,0]);
    if len(direction)!=3 or any(type(n) not in (int,float) for n in direction):raise ValueError('direzione')
    norm=sqrt(sum(n*n for n in direction));
    if not norm or norm==float('inf'):raise ValueError('direzione')
    d=[n/norm for n in direction];out=[]
    for q,h in known.items():
        X,Y=center(v['grid'],q);delta=(X-x,Y-y,h/1000-z);length=sqrt(sum(n*n for n in delta));proj=sum(n*m for n,m in zip(delta,d));perp=sqrt(max(0,length*length-proj*proj))
        included=length<=r if shape=='sphere' else (max(abs(n) for n in delta)<=r/2 if shape=='cube' else (dist((X,Y),(x,y))<=r and abs(delta[2])<=r if shape=='cylinder' else (0<=proj<=r and perp<=proj if shape=='cone' else 0<=proj<=r and perp<=float(v['grid']['size_m'])/2)))
        if included:out.append(list(q))
    return {'cells':sorted(out),'basis':'centri celle note; anteprima geometrica, nessuna propagazione/ostacoli/RAW'}

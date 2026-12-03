"""Optional hex/square vision, cones, dim/bright/mobile lights, private cell discovery."""
from copy import deepcopy
from math import dist,cos,radians,sqrt
from .positions import key
from .tactical_scene import cell,ident,number,flag
from .elevation import mm
from .fog_of_war import record,view as base_view
from .ray_geometry import Rays

def angle(a):return number(a,0,360)
def direction(a):return number(a,0,360)
def in_cone(a,b,heading,width):
    if width==360:return True
    x,y=b[0]-a[0],b[1]-a[1];n=(x*x+y*y)**.5
    return n<1e-9 or (x*cos(radians(heading))+y*cos(radians(heading-90)))/n >= cos(radians(width/2))-1e-9

def mutate(s,op,a):
    d=s.setdefault('vision_ext',{'sensors':{},'lights':{},'concealed':[],'revealed':{},'illumination':{}})
    i=a.get('id')
    if op=='sensor_set':
        s['actors'][i];d['sensors'][i]={'heading':direction(a.get('heading',0)),'cone':angle(a.get('cone',360))};return True
    if op=='light_profile_set':
        i=ident(i);bright=number(a['bright_m'],0,500);dim=number(a['dim_m'],bright,500)
        if 'carrier' in a:
            s['actors'][a['carrier']];v={'carrier':a['carrier'],'offset':mm(a.get('offset_m',1.5))}
        else:v={'at':list(cell(s,a['at'])),'z':mm(a['height_m'])}
        d['lights'][i]=v|{'bright':bright,'dim':dim,'heading':direction(a.get('heading',0)),'cone':angle(a.get('cone',360))};return True
    if op=='light_profile_remove':del d['lights'][i];return True
    if op=='conceal_cell':
        k=key(cell(s,a['at']))
        if any(k in f.get('cells',{}) for f in s['fog'].values()):raise ValueError('cella già conosciuta: non cancellare memoria')
        if any(key(v['at'])==k for v in s['actors'].values()):raise ValueError('cella occupata')
        if k not in d['concealed']:d['concealed'].append(k);d['concealed'].sort()
        return True
    if op=='reveal_cell':
        s['actors'][i];k=key(cell(s,a['at']))
        if k not in d['concealed']:raise ValueError('non celata')
        v=d['revealed'].setdefault(i,[])
        if k not in v:v.append(k);v.sort()
        return True
    if op!='observe_precise':raise ValueError('operazione')
    if len(s['cells'])>2500:raise ValueError('limite prototipo 2500 celle')
    o=s['actors'][i];rays=Rays(s);eye=rays.xyz(o['at'],o['z']+o['eye']);sensor=d['sensors'].get(i,{'heading':0,'cone':360})
    forbidden=set(d['concealed'])-set(d['revealed'].get(i,[]));lights=[]
    for v in s['lights'].values():lights.append((rays.xyz(v['at'],v['z']),v['radius'],v['radius'],0,360))
    for v in d['lights'].values():
        if 'carrier' in v:
            carrier=s['actors'][v['carrier']];p=rays.xyz(carrier['at'],carrier['z']+v['offset'])
        else:p=rays.xyz(v['at'],v['z'])
        lights.append((p,v['bright'],v['dim'],v['heading'],v['cone']))
    def visibility(b):
        distance=dist(eye,b)
        if distance>o['range'] or not in_cone(eye,b,sensor['heading'],sensor['cone']) or not rays.clear(eye,b):return None
        level='bright' if s['ambient'] else None
        if not level:
            for p,bright,dim,heading,cone in lights:
                v=dist(p,b)
                if v<=dim and in_cone(p,b,heading,cone) and rays.clear(p,b):
                    if v<=bright:return 'bright'
                    level='dim'
        return level or ('darkvision' if distance<=o['darkvision'] else None)
    cs=set();illum={}
    for k,c in s['cells'].items():
        if k in forbidden:continue
        level=visibility(rays.xyz(c['at'],c['z']+100))
        if level:cs.add(k);illum[k]=level
    ids={j for j,x in s['actors'].items() if key(x['at']) not in forbidden and visibility(rays.xyz(x['at'],x['z']+x['eye']))}
    cs.add(key(o['at']));illum.setdefault(key(o['at']),'self')
    d['illumination'][i]=illum
    return record(s,i,cs,ids,precise=True)

def view(s,i):
    v=base_view(s,i);d=s['vision_ext'];hidden=set(d['concealed'])-set(d['revealed'].get(i,[]));own=key(s['actors'][i]['at']);hidden.discard(own)
    # Concealed geometry cannot reach the client even through shared terrain memory.
    v['cells']=[c for c in v['cells'] if key(c['at']) not in hidden];known={key(c['at']) for c in v['cells']}
    v['actors']=[a for a in v['actors'] if key(a['at']) not in hidden]
    v['links']=[x for x in v['links'] if key(x['a']) in known and key(x['b']) in known]
    v['volumes']=[{**x,'cells':[p for p in x['cells'] if key(p) in known]} for x in v['volumes'] if any(key(p) in known for p in x['cells'])]
    # A boundary towards a concealed cell must not expose a door control or destination.
    for w in v['walls']:
        q=[x+y for x,y in zip(w['a'],w['direction'])]
        if key(q) in hidden:w.update(open=False,label='parete')
    for c in v['cells']:
        if c['visibility']!='memory' and key(c['at']) in d['illumination'].get(i,{}):c['illumination']=d['illumination'][i][key(c['at'])]
    return v

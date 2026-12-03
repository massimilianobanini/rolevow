"""Optional Master-only geometric triggers. Proposals only, no GDR effects."""
from .spatial import point
from .positions import key
from .elevation import mm
from .tactical_movement import footprint,overlap

def set_region(s,a):
    cells={point(p) for p in a['cells']};lo,hi=mm(a['low_m']),mm(a['high_m'])
    if not cells or len(cells)>2500 or any(key(p) not in s['cells'] for p in cells) or hi<=lo:raise ValueError('regione')
    label=a['label'];effect=a['proposal'];
    if any(not isinstance(x,str) or not x.strip() or len(x)>256 for x in (label,effect)):raise ValueError('descrizione')
    s.setdefault('regions',{})[a['id']]={'cells':list(map(list,sorted(cells))),'low':lo,'high':hi,'label':label,'proposal':effect};return True

def inside(s,actor):
    fp=footprint(actor,tuple(actor['at']));z=actor['z'];h=actor['height']
    return {i for i,v in s.get('regions',{}).items() if fp&set(map(tuple,v['cells'])) and overlap(z,z+h,v['low'],v['high'])}

def changes(s,old,new):
    a,b=inside(s,old),inside(s,new);r=s.get('regions',{})
    return [{'region':r[i]['label'],'trigger':kind,'proposal':r[i]['proposal'],'basis':'solo Master; non applicato'} for kind,ids in [('enter',b-a),('exit',a-b)] for i in sorted(ids)]

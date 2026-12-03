"""Optional deterministic shape proposals; no auto-commit or change to known rooms."""
from random import Random
from .legacy import seed_for
from .spatial import footprint,occupancy,point
from .positions import portals

def rect(w,h):return {(x,y) for x in range(w) for y in range(h)}
TEMPLATES={
 'quadrata':rect(3,3),
 'rettangolare':rect(4,2),
 'corridoio_lungo':rect(6,1),
 'navata':rect(3,5),
 'a_L':rect(3,3)-{(1,1),(1,2),(2,1),(2,2)},
 'a_T':{(0,0),(1,0),(2,0),(1,1),(1,2),(1,3)},
 'a_U':rect(4,3)-{(1,1),(2,1),(1,2),(2,2)},
 'a_croce':{(1,0),(0,1),(1,1),(2,1),(1,2)},
 'a_gradoni':{(0,0),(1,0),(0,1),(1,1),(2,1),(1,2),(2,2),(3,2)},
 'ad_anello':rect(4,4)-{(1,1),(2,1),(1,2),(2,2)},
 'irregolare':{(0,0),(1,0),(2,0),(1,1),(2,1),(3,1),(0,2),(1,2),(2,2)},
 'due_ambienti_uniti':rect(2,2)|{(2,1)}|{(x+3,y+1) for x,y in rect(2,2)},
 'diagonale_a_scatti':{(0,0),(1,0),(1,1),(2,1),(2,2),(3,2),(3,3)},
 'a_ventaglio_discreto':{(2,0),(2,1),(1,1),(3,1),(0,2),(1,2),(2,2),(3,2),(4,2)},
 'alcove_laterali':{(1,y) for y in range(5)}|{(0,1),(2,1),(0,3),(2,3)},
 'camera_strozzata':rect(2,3)|{(2,1)}|{(x+3,y) for x,y in rect(2,3)}
}

def variants(cells):
    seen=set()
    for flip in (False,True):
        for turn in range(4):
            v=[]
            for x,y in cells:
                if flip:x=-x
                for _ in range(turn):x,y=-y,x
                v.append((x,y))
            ox=min(x for x,y in v);oy=min(y for x,y in v)
            result=tuple(sorted((x-ox,y-oy) for x,y in v))
            if result not in seen:seen.add(result);yield result

def query(s,a):
    if a.get('master') is not True:raise ValueError('solo Master')
    room=a['room'];seed=a['seed'];event=a['event'];count=a.get('count',4);avoid=a.get('avoid',[])
    if room not in s['rooms'] or type(seed) is not int or not isinstance(event,str) or type(count) is not int or not 1<=count<=8 or not isinstance(avoid,list) or any(not isinstance(x,str) for x in avoid):raise ValueError('input')
    if any(room in g['known_rooms'] for g in s['groups'].values()):raise ValueError('non rigenerare un ambiente noto')
    anchor=point(s['rooms'][room]['slot']);occ=occupancy(s);reserved={q for q,r in occ.items() if r!=room};required={anchor}
    for did,d in s['doors'].items():
        if room in (d['a'],d['b']):required.add(portals(s,did)[0 if room==d['a'] else 1])
    # Do not recommend removing cells already referenced by overlays or features.
    current=footprint(s,room);p=s.get('player',{});alt=s.get('altimetry',{});env=s.get('environment_v4',{})
    for field in ('markers','terrain','actors'):
        required|={tuple(v['at']) for v in p.get(field,{}).values() if tuple(v['at']) in current}
    required|={tuple(map(int,k.split(','))) for k in alt.get('surfaces',{}) if tuple(map(int,k.split(','))) in current}
    for v in env.get('world',{}).values():required|=set(map(tuple,v['cells']))&current
    rng=Random(seed_for(seed,event+'|'+room));names=[n for n in TEMPLATES if n not in set(avoid)];rng.shuffle(names);out=[];used=set()
    for name in names:
        options=[]
        for v in variants(TEMPLATES[name]):
            for ax,ay in v:
                q=frozenset((anchor[0]+x-ax,anchor[1]+y-ay,anchor[2]) for x,y in v)
                if q==current or q&reserved or not required<=q or q in used or any(abs(x)>10000 for c in q for x in c):continue
                options.append(q)
        if not options:continue
        options=sorted(set(options),key=lambda q:tuple(sorted(q)));q=rng.choice(options);used.add(q)
        out.append({'shape':name,'cells':[list(c) for c in sorted(q)],'cell_count':len(q),'status':'proposal_only'})
        if len(out)==count:break
    return out

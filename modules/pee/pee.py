"""PEE V0.1 original local reference model. No GDR-specific rules."""
import json, hashlib, copy, random
from collections import deque

VERSION = 'PEE-0.1'
DIRECTIONS = ((1,0), (0,1), (-1,0), (0,-1))

def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False)

def seed_for(seed, event_id):
    return int.from_bytes(hashlib.sha256(canonical([seed,event_id]).encode()).digest()[:8], 'big')

class Dungeon:
    def __init__(self, seed):
        if type(seed) is not int: raise ValueError('seed intero')
        self.seed=seed
        self.s={'rooms':{'R0':{'slot':[0,0,0],'kind':'entrata'}},'doors':{},'groups':{},'mode':'graph'}
        self.events=[]
        self.receipts={}

    def apply(self, eid, op, **args):
        if not isinstance(eid,str) or not eid.strip(): raise ValueError('ID')
        payload={'id':eid,'op':op,'args':args}
        signature=canonical(payload)
        if eid in self.receipts:
            if self.receipts[eid][0]!=signature: raise ValueError('ID in conflitto')
            return copy.deepcopy(self.receipts[eid][1])
        draft=copy.deepcopy(self.s)
        rooms,doors,groups=draft['rooms'],draft['doors'],draft['groups']
        if op=='group':
            g=args['group']; room=args.get('room','R0')
            if not isinstance(g,str) or not g or g in groups or room not in rooms: raise ValueError('gruppo')
            groups[g]={'room':room,'known_rooms':[room],'known_doors':[], 'door_observations':{}}; result={'group':g}
        elif op=='split':
            parent=groups[args['parent']];g=args['group']
            if not isinstance(g,str) or not g or g in groups:raise ValueError('gruppo')
            groups[g]=copy.deepcopy(parent);result={'group':g}
        elif op=='expand':
            source=args['room']; origin=rooms[source]['slot']; used={tuple(r['slot']) for r in rooms.values()}
            choices=[(origin[0]+dx,origin[1]+dy,origin[2]) for dx,dy in DIRECTIONS]
            free=[v for v in choices if v not in used]
            if not free: raise ValueError('nessuno spazio libero')
            rng=random.Random(seed_for(self.seed,eid)); slot=rng.choice(free)
            rid=f'R{len(rooms)}';did=f'D{len(doors)}';kind=args.get('kind','stanza')
            if not isinstance(kind,str) or not kind:raise ValueError('categoria')
            locked=args.get('locked',False);secret=args.get('secret',False)
            if type(locked) is not bool or type(secret) is not bool:raise ValueError('flag')
            rooms[rid]={'slot':list(slot),'kind':kind};doors[did]={'a':source,'b':rid,'locked':locked,'secret':secret}
            result={'room':rid,'door':did} # master-only
        elif op=='connect':
            a,b=args['a'],args['b']; pa,pb=rooms[a]['slot'],rooms[b]['slot']
            if a==b or sum(abs(x-y) for x,y in zip(pa,pb))!=1 or any({d['a'],d['b']}=={a,b} for d in doors.values()):raise ValueError('connessione')
            did=f'D{len(doors)}';doors[did]={'a':a,'b':b,'locked':False,'secret':False};result={'door':did}
        elif op=='discover':
            g=groups[args['group']];did=args['door'];d=doors[did]
            if g['room'] not in (d['a'],d['b']):raise ValueError('non adiacente')
            if d['secret'] and args.get('authorized') is not True:raise ValueError('segreto non scoperto')
            if did not in g['known_doors']:g['known_doors'].append(did)
            g['door_observations'][did]=d['locked']
            result={'door':did}
        elif op=='unlock':
            g=groups[args['group']];did=args['door'];d=doors[did]
            if did not in g['known_doors'] or g['room'] not in (d['a'],d['b']) or args.get('authorized') is not True:raise ValueError('apertura non autorizzata')
            d['locked']=False;g['door_observations'][did]=False;result={'door':did}
        elif op=='move':
            g=groups[args['group']];did=args['door'];d=doors[did]
            if did not in g['known_doors'] or d['locked'] or g['room'] not in (d['a'],d['b']):raise ValueError('passaggio non valido')
            for known_id in g['known_doors']:
                known_door=doors[known_id]
                if g['room'] in (known_door['a'],known_door['b']):g['door_observations'][known_id]=known_door['locked']
            g['room']=d['b'] if g['room']==d['a'] else d['a']
            for known_id in g['known_doors']:
                known_door=doors[known_id]
                if g['room'] in (known_door['a'],known_door['b']):g['door_observations'][known_id]=known_door['locked']
            if g['room'] not in g['known_rooms']:g['known_rooms'].append(g['room'])
            result={'room':g['room']}
        elif op=='mode':
            if args['mode'] not in ('graph','grid'):raise ValueError('modalità non supportata')
            draft['mode']=args['mode'];result={'mode':args['mode']}
        else: raise ValueError('operazione sconosciuta')
        self.s=draft;self.events.append(copy.deepcopy(payload));self.receipts[eid]=(signature,copy.deepcopy(result));return copy.deepcopy(result)

    def view(self, group):
        g=self.s['groups'][group];known=set(g['known_rooms']);rooms=self.s['rooms'];doors=self.s['doors']
        view={'current':g['room'],'rooms':[{'id':i,'kind':rooms[i]['kind']} for i in sorted(known)],'doors':[]}
        for did in g['known_doors']:
            d=doors[did];view['doors'].append({'id':did,'a':d['a'] if d['a'] in known else None,'b':d['b'] if d['b'] in known else None,'locked':d['locked'] if g['room'] in (d['a'],d['b']) else g['door_observations'][did]})
        if self.s['mode']=='grid':
            # Original geometry: 3x3 rooms at 5-unit intervals; only known rooms.
            for r in view['rooms']:
                x,y,z=rooms[r['id']]['slot'];r['rect']=[5*x,5*y,3,3,z]
        return view

    def reachable(self, start, *, ignore_locks=False):
        seen={start};q=deque([start])
        while q:
            a=q.popleft()
            for d in self.s['doors'].values():
                if d['locked'] and not ignore_locks:continue
                if a not in (d['a'],d['b']):continue
                b=d['b'] if a==d['a'] else d['a']
                if b not in seen:seen.add(b);q.append(b)
        return seen

    def snapshot(self):
        return canonical({'version':VERSION,'seed':self.seed,'events':self.events,'state':self.s})

    @classmethod
    def restore(cls, text):
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('chiave duplicata')
                d[k]=v
            return d
        record=json.loads(text,object_pairs_hook=unique)
        if record['version']!=VERSION:raise ValueError('versione')
        obj=cls(record['seed'])
        for event in record['events']:
            if event['id'] in obj.receipts:raise ValueError('evento duplicato nel log')
            obj.apply(event['id'],event['op'],**event['args'])
        if canonical(obj.s)!=canonical(record['state']):raise ValueError('stato non coerente')
        return obj

def render_svg(view):
    """Read-only map of the player-visible grid. No secret/full snapshot input."""
    from html import escape
    if not view['rooms'] or any('rect' not in r for r in view['rooms']):raise ValueError('griglia necessaria')
    coords={r['id']:r['rect'] for r in view['rooms']}
    xs=[r[0] for r in coords.values()];ys=[r[1] for r in coords.values()]
    scale=26; ox=min(xs)-1;oy=min(ys)-1
    w=(max(xs)-ox+4)*scale;h=(max(ys)-oy+4)*scale
    center=lambda r:((r[0]-ox+1.5)*scale,(r[1]-oy+1.5)*scale)
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Mappa delle stanze note">',f'<rect width="{w}" height="{h}" fill="#f5f1e8"/>']
    for d in view['doors']:
        if d['a'] in coords and d['b'] in coords:
            x,y=center(coords[d['a']]);xx,yy=center(coords[d['b']]);color='#b45309' if d['locked'] else '#64748b'
            lines.append(f'<path d="M{x} {y} L{xx} {yy}" stroke="{color}" stroke-width="12"/>')
    for rid,r in coords.items():
        x,y=(r[0]-ox)*scale,(r[1]-oy)*scale;fill='#c5d9c4' if rid==view['current'] else '#ffffff'
        lines.append(f'<rect x="{x}" y="{y}" width="{r[2]*scale}" height="{r[3]*scale}" fill="{fill}" stroke="#344054" stroke-width="2"/>')
        lines.append(f'<text x="{x+39}" y="{y+34}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#182230">{escape(rid)}</text>')
        if rid==view['current']:lines.append(f'<text x="{x+39}" y="{y+52}" text-anchor="middle" font-family="sans-serif" font-size="10" fill="#182230">Gruppo</text>')
    lines.append('</svg>');return '\n'.join(lines)

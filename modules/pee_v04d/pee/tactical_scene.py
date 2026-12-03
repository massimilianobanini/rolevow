"""Opt-in standalone tactical scene; explicit import, no silent mutation of V0.4A."""
from copy import deepcopy
from math import isfinite
import json
from .legacy import canonical
from .grid_profiles import grid,neighbors,measure
from .spatial import point,occupancy
from .positions import key,authorized
from .elevation import mm
from .engine import load
VERSION='PEE-tactical-0.4B-private'

def number(v,lo=0,hi=10000):
    if type(v) not in (int,float) or not isfinite(v) or not lo<=v<=hi:raise ValueError('numero')
    return v

def ident(v):
    if not isinstance(v,str) or not v.strip() or len(v)>128:raise ValueError('ID o etichetta')
    return v

def flag(a,k,default=False):
    v=a.get(k,default)
    if type(v) is not bool:raise ValueError(k)
    return v

def cell(s,q):
    q=point(q)
    if key(q) not in s['cells']:raise ValueError('cella non definita')
    return q

class TacticalScene:
    def __init__(self,kind='square',size=5,unit='ft',diagonal='orthogonal',ambient=True):
        if type(ambient) is not bool:raise ValueError('luce ambientale')
        self.config=dict(kind=kind,size=size,unit=unit,diagonal=diagonal,ambient=ambient)
        self.s=dict(grid=grid(kind,size,unit,diagonal),ambient=ambient,cells={},walls={},volumes={},actors={},lights={},links={},fog={},discovered={},history=[])
        self.events=[];self.receipts={}
    def apply(self,eid,op,**a):
        ident(eid);authorized(a);e={'id':eid,'op':op,'args':a};sig=canonical(e)
        if eid in self.receipts:
            if self.receipts[eid][0]!=sig:raise ValueError('ID in conflitto')
            return deepcopy(self.receipts[eid][1])
        draft=deepcopy(self.s);r=self._mutate(draft,op,a)
        # Every geometry edit preserves existing actors; reject rather than silently displace.
        if op in ('cell_set','wall_set','wall_state','volume_set','actor_set'):
            m=load('tactical_movement') if draft['actors'] else None
            for i,v in draft['actors'].items():
                if not m.valid(draft,v,tuple(v['at']),v['z'],i,'walk' if v['grounded'] else None):raise ValueError('collisione o appoggio incompatibile')
        self.s=draft;self.events.append(deepcopy(e));self.receipts[eid]=(sig,deepcopy(r));return deepcopy(r)
    def _mutate(self,s,op,a):
        if op=='cell_set':
            q=point(a['at']);z=mm(a['height_m']);surface=flag(a,'surface',True)
            if surface and any(v['surface'] and tuple(v['at'])[:2]==q[:2] and v['z']==z and tuple(v['at'])!=q for v in s['cells'].values()):raise ValueError('superficie duplicata')
            s['cells'][key(q)]={'at':list(q),'z':z,'surface':surface,'cost':number(a.get('cost',1),1,100),'label':ident(a.get('label','terreno'))};return True
        if op=='ambient_set':s['ambient']=flag(a,'enabled');return True
        if op=='motif_record':
            name=ident(a['motif']);s['history'].append(name);return True
        i=ident(a['id']) if 'id' in a else None
        if op=='wall_state':
            v=s['walls'][i];v['open']=flag(a,'open');return True
        if op=='volume_remove':
            del s['volumes'][i];return True
        if op=='region_set':return load('scene_regions').set_region(s,a)
        if op=='wall_set':
            p,q=cell(s,a['a']),cell(s,a['b']);g=s['grid'];ds=abs(p[0]-q[0])+abs(p[1]-q[1]);
            if q not in neighbors({**g,'diagonal':'orthogonal'},p):raise ValueError('parete su lato non valido')
            lo,hi=mm(a['low_m']),mm(a['high_m']);
            if lo>=hi:raise ValueError('intervallo')
            from .tactical_movement import overlap,footprint
            if any(j!=i and {tuple(v['a']),tuple(v['b'])}=={p,q} and overlap(lo,hi,v['low'],v['high']) for j,v in s['walls'].items()):raise ValueError('apertura duplicata')
            v={'a':list(p),'b':list(q),'low':lo,'high':hi,'opaque':flag(a,'opaque',True),'blocks':flag(a,'blocks',True),'open':flag(a,'open'),'secret':flag(a,'secret'),'label':ident(a.get('label','parete'))}
            if v['blocks'] and not v['open'] and any({p,q}<=footprint(x,tuple(x['at'])) and overlap(lo,hi,x['z'],x['z']+x['height']) for x in s['actors'].values()):raise ValueError('parete attraversa creatura')
            s['walls'][i]=v;return True
        if op=='volume_set':
            cs=[cell(s,q) for q in a['cells']];lo,hi=mm(a['low_m']),mm(a['high_m']);
            if not 1<=len(cs)<=256 or len(set(cs))!=len(cs) or hi<=lo:raise ValueError('volume')
            from .tactical_movement import overlap
            v={'cells':list(map(list,cs)),'low':lo,'high':hi,'opaque':flag(a,'opaque',True),'blocks':flag(a,'blocks',True),'secret':flag(a,'secret'),'label':ident(a.get('label','ostacolo'))}
            if v['blocks'] and any(j!=i and x['blocks'] and {q[:2] for q in cs}&{tuple(q[:2]) for q in x['cells']} and overlap(lo,hi,x['low'],x['high']) for j,x in s['volumes'].items()):raise ValueError('volumi solidi sovrapposti')
            s['volumes'][i]=v;return True
        if op=='light_remove':
            del s['lights'][i];return True
        if op=='light_set':
            q=cell(s,a['at']);s['lights'][i]={'at':list(q),'z':mm(a['height_m']),'radius':number(a['radius_m'],0,500)};return True
        if op=='actor_set':
            q=cell(s,a['at']);z=mm(a['height_m']);h=mm(a.get('body_m',1.8));eye=mm(a.get('eye_m',1.6));fp=a.get('footprint',[[0,0]])
            if not 0<eye<=h or not 1<=len(fp)<=64 or any(len(p)!=2 or any(type(x) is not int or abs(x)>8 for x in p) for p in fp) or [0,0] not in fp or len(set(map(tuple,fp)))!=len(fp):raise ValueError('impronta o altezza')
            modes=a.get('modes',['walk']);
            if not modes or any(m not in ('walk','fly','climb','jump','fall') for m in modes):raise ValueError('modalità')
            if i in s['actors']:raise ValueError('attore già presente; usa move')
            s['actors'][i]={'at':list(q),'z':z,'height':h,'eye':eye,'footprint':deepcopy(fp),'grounded':flag(a,'grounded',True),'modes':list(modes),'label':ident(a['label']),'range':number(a.get('range_m',30),0,500),'darkvision':number(a.get('darkvision_m',0),0,500),'secret':flag(a,'secret'),'parity':0};return True
        if op=='link_set':
            p,q=cell(s,a['a']),cell(s,a['b']);m=a['mode'];z,Z=mm(a['from_m']),mm(a['to_m'])
            if m not in ('walk','fly','climb','jump','fall') or (p,z)==(q,Z):raise ValueError('link')
            s['links'][i]={'a':list(p),'b':list(q),'z1':z,'z2':Z,'mode':m,'cost':number(a['cost'],.001,10000),'secret':flag(a,'secret')};return True
        if op=='movement_reset':
            s['actors'][i]['parity']=0;return True
        if op=='move':
            actor=s['actors'][i];p=tuple(actor['at']);z=actor['z'];q=cell(s,a['to']);Z=mm(a['height_m']);mode=a.get('mode','walk');parity=actor['parity']
            if type(parity) is not int or parity not in (0,1):raise ValueError('parità diagonale')
            c,parity=load('tactical_movement').step(s,i,p,q,z,Z,mode,parity)
            if 'budget' in a and c>number(a['budget']):raise ValueError('budget insufficiente')
            grounded=s['cells'][key(q)]['surface'] and s['cells'][key(q)]['z']==Z
            old=deepcopy(actor);actor.update(at=list(q),z=Z,grounded=grounded,parity=parity);result={'cost_cells':c,'parity':parity,'at':list(q),'height_mm':Z}
            if s.get('regions'):result['master_proposals']=load('scene_regions').changes(s,old,actor)
            return result
        if op=='discover':
            who=ident(a['observer']);s['actors'][who];kind=a['kind'];
            if kind not in ('walls','volumes','actors','links') or i not in s[kind]:raise ValueError('segreto')
            d=s['discovered'].setdefault(who,[]);k=kind+':'+i
            if k not in d:d.append(k)
            return True
        if op=='observe':return load('fog_of_war').observe(s,i,a)
        if op=='share':return load('fog_of_war').share(s,a)
        raise ValueError('operazione sconosciuta')
    def query(self,name,**a):
        if name=='view':return load('fog_of_war').view(self.s,a['observer'])
        if name=='map':return load('fog_renderer').draw(self.query('view',**a),a)
        if name=='measure':
            v=self.query('view',**a);seen={tuple(x['at']):x['z'] for x in v['cells']};p,q=point(a['from']),point(a['to']);
            if p not in seen or q not in seen:return None
            return measure(self.s['grid'],p,q,seen[p],seen[q])
        if name=='route':return load('known_route').route(self.query('view',**a),a)
        if name=='aoe':return load('area_effect').preview(self.query('view',**a),a)
        if name=='history':
            if a.get('master') is not True:raise ValueError('solo Master')
            return deepcopy(self.s['history'])
        raise ValueError('query')
    def snapshot(self):return canonical({'version':VERSION,'config':self.config,'events':self.events,'state':self.s})
    @classmethod
    def restore(cls,text):
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('chiave duplicata')
                d[k]=v
            return d
        r=json.loads(text,object_pairs_hook=unique)
        if r['version']!=VERSION:raise ValueError('versione')
        obj=cls(**r['config'])
        for e in r['events']:
            if e['id'] in obj.receipts:raise ValueError('evento duplicato')
            obj.apply(e['id'],e['op'],**e['args'])
        if canonical(obj.s)!=canonical(r['state']):raise ValueError('stato incoerente')
        return obj

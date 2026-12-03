"""V0.3 optional player map layer. V0.2 is preserved as the replay authority."""
from .engine import Engine, load
from .legacy import canonical
from copy import deepcopy
import json
VERSION='PEE-0.3-private'
OPS={'position':'positions','walk':'positions','marker_set':'markers','marker_remove':'markers',
     'marker_observe':'markers','note_set':'markers','note_remove':'markers',
     'actor_place':'actors','actor_step':'actors','actor_remove':'actors','actor_status':'actors','actor_observe':'actors','actor_transfer':'actors','portal_connect':'portals','terrain_set':'terrain','terrain_observe':'terrain','scale_set':'positions'}
QUERIES={'player_view':'player_view','player_map':'player_renderer','player_path':'player_path','audit':'audit'}
class PlayerEngine(Engine):
    def __init__(self,seed):
        super().__init__(seed)
        self._baseline=super().snapshot();self._start=0;self._map_cache={}
    @classmethod
    def migrate(cls,snapshot):
        old=Engine.restore(snapshot);obj=cls(old.seed)
        obj.s=old.s;obj.events=old.events;obj.receipts=old.receipts
        obj._baseline=old.snapshot();obj._start=len(old.events)
        # Fail closed on incompatible historical topology, never repair it invisibly.
        errors=load('audit').check(obj.s)['errors']
        if errors:raise ValueError('migrazione: '+ '; '.join(errors))
        return obj
    def apply(self,eid,op,**args):
        if not isinstance(eid,str) or not eid.strip():raise ValueError('ID')
        payload={'id':eid,'op':op,'args':args};sig=canonical(payload)
        if eid in self.receipts:
            if self.receipts[eid][0]!=sig:raise ValueError('ID in conflitto')
            return deepcopy(self.receipts[eid][1])
        if op in OPS:
            draft=deepcopy(self.s);result=load(OPS[op]).mutate(draft,op,args)
            self.s=draft;self.events.append(deepcopy(payload));self.receipts[eid]=(sig,deepcopy(result));return deepcopy(result)
        if op=='connect':
            p,q=(self.s['rooms'][args[k]]['slot'] for k in ('a','b'))
            if p[2]!=q[2]:raise ValueError('usa stairs per collegamenti verticali')
        # Check precise position and physical blocking before committing a room transition.
        precise=self.s.get('player',{}).get('positions',{})
        if op=='move' and args.get('group') in precise:
            load('positions').check_cross(self.s,args)
        elif op=='move' and self.s.get('player',{}).get('terrain'):
            d=self.s['doors'][args['door']];g=self.s['groups'][args['group']];target=d['b'] if g['room']==d['a'] else d['a']
            if load('positions').blocked(self.s,self.s['rooms'][target]['slot']):raise ValueError('cella di arrivo bloccata')
        elif op=='group' and self.s.get('player',{}).get('terrain'):
            if load('positions').blocked(self.s,self.s['rooms'][args.get('room','R0')]['slot']):raise ValueError('cella iniziale bloccata')
        # Snapshot old objects for rollback; legacy operations already use copy-on-write.
        old=self.s;n=len(self.events)
        try:
            result=super().apply(eid,op,**args)
            if op=='move' and args['group'] in precise:load('positions').after_cross(self.s,args)
            if op=='split' and args['parent'] in precise:load('positions').after_split(self.s,args)
            if op=='split' and 'player' in self.s:load('markers').after_split(self.s,args)
            if op in ('shape','place','expand','connect','stairs') and 'player' in self.s:
                # Preserve all overlays already placed on cells, even in undiscovered rooms.
                errs=load('audit').check(self.s)['errors']
                if errs:raise ValueError('; '.join(errs))
            return result
        except Exception:
            self.s=old;del self.events[n:];self.receipts.pop(eid,None);raise
    def query(self,name,**args):
        if name=='player_map':
            # Cache bounded by count, keyed by authorized projection, not full hidden state.
            v=load('player_view').project(self.s,args)
            opts=load('player_renderer').options(args)
            if 'route_target' in args:
                route=load('player_path').query(self.s,'player_path',{'group':args['group'],'target':args['route_target'],'vertical':args.get('vertical',False)})
                v['route']=route
            key=canonical([v,opts]);cached=self._map_cache.get(key)
            if cached is not None:return cached
            svg=load('player_renderer').render(v,opts)
            if len(self._map_cache)>=8:self._map_cache.pop(next(iter(self._map_cache)))
            self._map_cache[key]=svg;return svg
        if name in ('los','light') and args.get('group') in self.s.get('player',{}).get('positions',{}):return load('player_visibility').query(self.s,name,args)
        if name=='path' and args.get('group') in self.s.get('player',{}).get('positions',{}):return load('player_path').query(self.s,name,args)
        if name in QUERIES:return load(QUERIES[name]).query(self.s,name,args)
        return super().query(name,**args)
    def snapshot(self):
        return canonical({'version':VERSION,'baseline':json.loads(self._baseline),'events':self.events[self._start:],'state':self.s})
    @classmethod
    def restore(cls,text):
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('chiave duplicata')
                d[k]=v
            return d
        record=json.loads(text,object_pairs_hook=unique)
        if record['version']!='PEE-0.3-private':return cls.migrate(text)
        obj=cls.migrate(canonical(record['baseline']))
        for event in record['events']:
            if event['id'] in obj.receipts:raise ValueError('evento duplicato')
            obj.apply(event['id'],event['op'],**event['args'])
        if canonical(obj.s)!=canonical(record['state']):raise ValueError('stato non coerente')
        return obj

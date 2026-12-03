"""Private V0.4A opt-in layer; historical APIs and modules are unchanged."""
from copy import deepcopy
import json
from .player_engine import PlayerEngine
from .engine import load
from .legacy import canonical
VERSION='PEE-0.4A-private'
OPS={k:'elevation' for k in ('floor_height_set','surface_height_set','surface_height_observe','actor_height_set','actor_height_observe')}
OPS.update({k:'environment_features' for k in ('feature_set','feature_remove','feature_observe')})

class AltitudeEngine(PlayerEngine):
    def __init__(self,seed):
        super().__init__(seed);self._v4_baseline=PlayerEngine.snapshot(self);self._v4_start=0;self._v4_cache={}
    @classmethod
    def migrate(cls,snapshot):
        old=PlayerEngine.restore(snapshot);obj=cls(old.seed);obj.s=deepcopy(old.s);obj.events=deepcopy(old.events);obj.receipts=deepcopy(old.receipts)
        obj._baseline=old._baseline;obj._start=old._start;obj._v4_baseline=old.snapshot();obj._v4_start=len(old.events);return obj
    def apply(self,eid,op,**args):
        if not isinstance(eid,str) or not eid.strip():raise ValueError('ID')
        payload={'id':eid,'op':op,'args':args};sig=canonical(payload)
        if eid in self.receipts:
            if self.receipts[eid][0]!=sig:raise ValueError('ID in conflitto')
            return deepcopy(self.receipts[eid][1])
        if op in OPS:
            draft=deepcopy(self.s);result=load(OPS[op]).mutate(draft,op,args);self.s=draft;self.events.append(deepcopy(payload));self.receipts[eid]=(sig,deepcopy(result));return deepcopy(result)
        before=self.s;n=len(self.events)
        try:
            result=super().apply(eid,op,**args)
            if op in ('split','actor_place','actor_remove','actor_observe') and 'altimetry' in self.s:load('elevation').after(self.s,op,args)
            if op=='split' and 'environment_v4' in self.s:load('environment_features').after(self.s,op,args)
            if op in ('shape','place','expand','stairs','connect','portal_connect'):
                errors=[]
                if 'altimetry' in self.s:errors+=load('elevation').audit(self.s)
                if 'environment_v4' in self.s:errors+=load('environment_features').audit(self.s)
                if errors:raise ValueError('; '.join(errors))
            return result
        except Exception:
            self.s=before;del self.events[n:];self.receipts.pop(eid,None);raise
    def project(self,args):
        v=load('player_view').project(self.s,args);g=args['group']
        if 'altimetry' in self.s:load('elevation').project(self.s,v,g)
        if 'environment_v4' in self.s:load('environment_features').project(self.s,v,g)
        return v
    def query(self,name,**args):
        if name=='environment_suggest':return load('environment_features').suggest(self.s,args)
        if name=='volume_probe':return load('environment_features').probe(self.s,args)
        if name=='layout_suggest':return load('layout_variations').query(self.s,args)
        if name=='measure_3d':return load('distance_units').measure(self.s,args)
        if name=='audit':
            r=super().query(name,**args)
            if 'altimetry' in self.s:r['errors']+=load('elevation').audit(self.s)
            if 'environment_v4' in self.s:r['errors']+=load('environment_features').audit(self.s)
            return r
        if name=='player_view':return self.project(args)
        if name=='player_map' and ('altimetry' in self.s or 'environment_v4' in self.s):
            v=self.project(args);opts=load('player_renderer').options(args)
            if 'route_target' in args: v['route']=load('player_path').query(self.s,'player_path',{'group':args['group'],'target':args['route_target'],'vertical':args.get('vertical',False)})
            # Unobserved elements cannot change the graphic or force the advanced renderer.
            if not (v.get('elevations') or v.get('environment') or any('height_tag' in a for a in v.get('actors',[]))):return super().query(name,**args)
            key=canonical([v,opts]);cached=self._v4_cache.get(key)
            if cached is not None:return cached
            svg=load('altitude_renderer').draw(v,opts)
            if len(self._v4_cache)>=8:self._v4_cache.pop(next(iter(self._v4_cache)))
            self._v4_cache[key]=svg;return svg
        return super().query(name,**args)
    def snapshot(self):return canonical({'version':VERSION,'baseline':json.loads(self._v4_baseline),'events':self.events[self._v4_start:],'state':self.s})
    @classmethod
    def restore(cls,text):
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('chiave duplicata')
                d[k]=v
            return d
        record=json.loads(text,object_pairs_hook=unique)
        if record['version']!=VERSION:return cls.migrate(text)
        obj=cls.migrate(canonical(record['baseline']))
        for e in record['events']:
            if e['id'] in obj.receipts:raise ValueError('evento duplicato')
            obj.apply(e['id'],e['op'],**e['args'])
        if canonical(obj.s)!=canonical(record['state']):raise ValueError('stato non coerente')
        return obj

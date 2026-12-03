"""Private V0.2 candidate. Event dispatch; optional feature imports on demand."""
from .legacy import Dungeon, canonical
from copy import deepcopy
from importlib import import_module
import json
VERSION = 'PEE-0.2-private'
OPS = {'stairs':'multi_floor','shape':'collision','place':'collision',
       'door_state':'line_of_sight','light_set':'dynamic_lighting',
       'light_remove':'dynamic_lighting','hazard_set':'environment',
       'hazard_step':'environment','key_bind':'keys','key_acquire':'keys',
       'key_unlock':'keys'}
QUERIES = {'floors':'multi_floor','los':'line_of_sight','light':'dynamic_lighting',
           'path':'tactical_grid','map':'renderer','content':'content','key_plan':'keys',
           'hazards':'environment'}

def load(name):
    return import_module('.'+name, __package__)

class Engine(Dungeon):
    def apply(self,eid,op,**args):
        if not isinstance(eid,str) or not eid.strip(): raise ValueError('ID')
        payload={'id':eid,'op':op,'args':args}; signature=canonical(payload)
        if eid in self.receipts:
            if self.receipts[eid][0]!=signature: raise ValueError('ID in conflitto')
            return deepcopy(self.receipts[eid][1])
        if op in OPS:
            draft=deepcopy(self.s)
            result=load(OPS[op]).mutate(draft,op,args)
            self.s=draft;self.events.append(deepcopy(payload));self.receipts[eid]=(signature,deepcopy(result))
            return deepcopy(result)
        # Base ops retain semantics. Only loaded extensions can add constraints.
        features=self.s.get('features',{})
        if op=='move' and args.get('door') in features.get('closed',[]): raise ValueError('porta chiusa')
        if op=='unlock' and args.get('door') in features.get('key_bindings',{}): raise ValueError('usa key_unlock')
        if op in ('expand','connect') and features.get('shapes'):
            old=self.s; n=len(self.events)
            try:
                result=super().apply(eid,op,**args)
                load('collision').validate(self.s)
                return result
            except Exception:
                self.s=old; del self.events[n:];self.receipts.pop(eid,None);raise
        result=super().apply(eid,op,**args)
        if op in ('discover','move') and 'closed' in features:
            g=self.s['groups'][args['group']]
            for did in g['known_doors']:
                d=self.s['doors'][did]
                if g['room'] in (d['a'],d['b']):g.setdefault('closed_observations',{})[did]=did in features['closed']
        return result

    def reachable(self,start,*,ignore_locks=False):
        if start not in self.s['rooms']:raise ValueError('origine')
        seen={start};todo=[start];closed=self.s.get('features',{}).get('closed',[])
        while todo:
            a=todo.pop()
            for did,d in self.s['doors'].items():
                if did in closed or (d['locked'] and not ignore_locks):continue
                if a not in (d['a'],d['b']):continue
                b=d['b'] if a==d['a'] else d['a']
                if b not in seen:seen.add(b);todo.append(b)
        return seen

    def view(self,group):
        v=super().view(group);g=self.s['groups'][group];f=self.s.get('features',{})
        if 'closed' in f:
            for d in v['doors']:
                d['closed']=g.get('closed_observations',{}).get(d['id'])
        if self.s['mode']=='grid' and (f.get('shapes') or f.get('stairs')):
            # Legacy rectangles are not authoritative for advanced geometry.
            for r in v['rooms']:r.pop('rect',None)
            v['advanced_map_available']=True
        return v

    def query(self,name,**args):
        if name not in QUERIES: raise ValueError('query sconosciuta')
        return load(QUERIES[name]).query(self.s,name,args)

    def snapshot(self):
        return canonical({'version':VERSION,'seed':self.seed,'events':self.events,'state':self.s})

    @classmethod
    def restore(cls,text):
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d: raise ValueError('chiave duplicata')
                d[k]=v
            return d
        record=json.loads(text,object_pairs_hook=unique)
        if record['version'] not in (VERSION,'PEE-0.1'): raise ValueError('versione')
        obj=cls(record['seed'])
        for event in record['events']:
            if event['id'] in obj.receipts: raise ValueError('evento duplicato nel log')
            if record['version']=='PEE-0.1' and event['op'] in OPS: raise ValueError('evento incompatibile')
            obj.apply(event['id'],event['op'],**event['args'])
        if canonical(obj.s)!=canonical(record['state']): raise ValueError('stato non coerente')
        return obj

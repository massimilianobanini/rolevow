"""Private transaction boundary. One authoritative tactical snapshot; no duplicate RPG state.
Trusted host API, not user authentication. Old narrative checkpoint is read-only recovery.
"""
import json
from hashlib import sha256
from copy import deepcopy
from .legacy import canonical


def digest(value):
    return sha256(value.encode('utf-8')).hexdigest()


def strict_json(text):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d: raise ValueError('chiave duplicata')
            d[k]=v
        return d
    return json.loads(text,object_pairs_hook=pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('numero non finito')))


class SpatialSession:
    VERSION='PEE-authority-0.4C-private'
    def __init__(self, tactical_snapshot, *, master=False, narrative_archive=None, reconciliation=None):
        if master is not True: raise ValueError('solo Master')
        from .scene_next import SceneNext
        self.scene=SceneNext.restore(tactical_snapshot)
        if narrative_archive is not None:
            from .altitude_engine import AltitudeEngine
            AltitudeEngine.restore(narrative_archive)
            if not isinstance(reconciliation,str) or not reconciliation.strip(): raise ValueError('riconciliazione esplicita necessaria')
        self.archive=narrative_archive;self.reconciliation=reconciliation
        self.initial=self.scene.snapshot();self._expected_hash=digest(self.initial);self.commands=[];self.receipts={}
    def _verify_authority(self):
        if digest(self.scene.snapshot())!=self._expected_hash:raise ValueError('modifica fuori dal confine transazionale')
    @property
    def revision(self): return len(self.commands)
    def commit(self,event_id,operation,*,expected_revision,master=False,adapter_receipt,**args):
        if master is not True:raise ValueError('solo Master')
        if not isinstance(adapter_receipt,str) or not adapter_receipt.strip() or len(adapter_receipt)>512:raise ValueError('decisione/ruling del Master o adapter mancante')
        self._verify_authority()
        if type(expected_revision) is not int:raise ValueError('revisione')
        command=dict(event_id=event_id,operation=operation,expected_revision=expected_revision,adapter_receipt=adapter_receipt,args=args)
        sig=canonical(command)
        if event_id in self.receipts:
            if self.receipts[event_id][0]!=sig:raise ValueError('ID in conflitto')
            return deepcopy(self.receipts[event_id][1])
        if expected_revision!=self.revision:raise ValueError('revisione obsoleta; riconciliare prima di riprovare')
        if event_id in self.scene.receipts:raise ValueError('ID già nella baseline')
        r=self.scene.apply(event_id,operation,authorized=True,**args)
        self._expected_hash=digest(self.scene.snapshot())
        result={'revision':self.revision+1,'result':r}
        self.commands.append(deepcopy(command));self.receipts[event_id]=(sig,deepcopy(result));return deepcopy(result)
    def player_output(self,observer,name='view',*,master=False,**options):
        if master is not True:raise ValueError('il Master deve autorizzare il destinatario')
        if name not in ('view','map','player_html','player_json','measure','route','aoe','tactical_preview'):raise ValueError('output non destinato al giocatore')
        self._verify_authority()
        return self.scene.query(name,observer=observer,**options)
    def player_view(self,observer,*,master=False):
        return self.player_output(observer,master=master)
    def player_export(self,observer,*,master=False):
        return canonical(self.player_view(observer,master=master))
    def snapshot(self,*,master=False):
        if master is not True:raise ValueError('solo Master')
        self._verify_authority()
        return canonical(dict(version=self.VERSION,initial=self.initial,archive=self.archive,reconciliation=self.reconciliation,commands=self.commands,final=self.scene.snapshot()))
    @classmethod
    def restore(cls,text,*,master=False):
        if master is not True:raise ValueError('solo Master')
        r=strict_json(text)
        if r['version']!=cls.VERSION:raise ValueError('versione')
        obj=cls(r['initial'],master=True,narrative_archive=r['archive'],reconciliation=r['reconciliation'])
        for c in r['commands']:
            if c['event_id'] in obj.receipts:raise ValueError('evento duplicato')
            obj.commit(c['event_id'],c['operation'],expected_revision=c['expected_revision'],master=True,adapter_receipt=c['adapter_receipt'],**c['args'])
        if obj.scene.snapshot()!=r['final']:raise ValueError('stato finale incoerente')
        return obj

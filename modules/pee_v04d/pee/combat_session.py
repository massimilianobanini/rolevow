"""New optional authority boundary; migration from V0.4C is an explicit frozen cutover."""
from .session_authority import SpatialSession,digest,strict_json
from .scene_combat import SceneCombat
from .legacy import canonical
from copy import deepcopy

class CombatSession(SpatialSession):
    VERSION='PEE-authority-0.4D-private'
    def __init__(self,tactical_snapshot,*,master=False,narrative_archive=None,reconciliation=None):
        if master is not True:raise ValueError('solo Master')
        self.scene=SceneCombat.restore(tactical_snapshot)
        if narrative_archive is not None:
            from .altitude_engine import AltitudeEngine
            AltitudeEngine.restore(narrative_archive)
            if not isinstance(reconciliation,str) or not reconciliation.strip():raise ValueError('riconciliazione esplicita necessaria')
        self.archive=narrative_archive;self.reconciliation=reconciliation;self.initial=self.scene.snapshot();self._expected_hash=digest(self.initial);self.commands=[];self.receipts={}
    def player_output(self,observer,name='view',*,master=False,**options):
        if master is not True:raise ValueError('destinatario non autorizzato')
        if name not in ('effect_preview','effect_map','effects_map','known_threat_overlay','threat_map'):
            return super().player_output(observer,name,master=master,**options)
        self._verify_authority();return self.scene.query(name,observer=observer,**options)
    def master_query(self,name,*,master=False,**options):
        if master is not True:raise ValueError('solo Master')
        self._verify_authority();return self.scene.query(name,master=True,**options)
    @classmethod
    def migrate_c(cls,snapshot,*,master=False,receipt):
        if master is not True or not isinstance(receipt,str) or not receipt.strip():raise ValueError('cutover esplicito')
        old=SpatialSession.restore(snapshot,master=True)
        new=cls(old.scene.snapshot(),master=True,narrative_archive=old.archive,reconciliation=old.reconciliation)
        return new,{'previous_authority_sha256':digest(snapshot),'previous_revision':old.revision,'basis':'archiviare originale separatamente, nuova baseline; nessun doppio aggiornamento'}

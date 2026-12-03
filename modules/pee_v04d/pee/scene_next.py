"""Additive private candidate. Legacy 0.4B snapshots replay unchanged; new features opt in."""
from copy import deepcopy
from .tactical_scene import TacticalScene, VERSION as OLD_VERSION, ident, number, cell, flag
from .legacy import canonical
from .session_authority import strict_json
from .engine import load
from .elevation import mm
from .positions import key
VERSION='PEE-tactical-0.4C-private'

class SceneNext(TacticalScene):
    def _mutate(self,s,op,a):
        if op=='move_observe':
            actor=a['id'];mode=a['movement_op']
            if mode not in ('move','budget_move'):raise ValueError('movimento')
            if not isinstance(a.get('movement'),dict) or 'id' in a['movement'] or 'authorized' in a['movement']:raise ValueError('parametri movimento')
            r=self._mutate(s,mode,{'id':actor,**a['movement']})
            # Resolve material new consequences before observing the changed scene.
            if r.get('master_proposals'):return {'movement':r,'observation':'pending_master_resolution'}
            load('vision_profiles').mutate(s,'observe_precise',{'id':actor})
            return {'movement':r,'observation':'completed'}
        if op=='barrier_projectiles':
            kind=a['kind']
            if kind not in ('walls','volumes'):raise ValueError('barriera')
            s[kind][a['id']]['projectiles']=flag(a,'blocks');return True
        if op in ('sensor_set','light_profile_set','light_profile_remove','conceal_cell','reveal_cell','observe_precise'):
            return load('vision_profiles').mutate(s,op,a)
        if op=='observe' and s.get('vision_ext'):
            raise ValueError('usa observe_precise dopo attivazione dei profili')
        if op in ('move','movement_reset') and a.get('id') in s.get('budgets',{}):raise ValueError('usa budget_move o budget_reset')
        if op in ('budget_set','budget_move','budget_reset'):
            return load('action_budget').mutate(self,s,op,a)
        if op in ('mechanism_set','mechanism_trigger'):
            return load('mechanisms').mutate(self,s,op,a)
        if op in ('wall_set','volume_set'):
            kind='walls' if op=='wall_set' else 'volumes';old=s[kind].get(a['id'],{});projectiles=old.get('projectiles');result=super()._mutate(s,op,a)
            if projectiles is not None:s[kind][a['id']]['projectiles']=projectiles
            return result
        return super()._mutate(s,op,a)
    def query(self,name,**a):
        if name=='view' and self.s.get('vision_ext'):
            return load('vision_profiles').view(self.s,a['observer'])
        if name=='cover_preview':
            if a.get('master') is not True:raise ValueError('solo Master')
            return load('cover_preview').sample(self.s,a['attacker'],a['target'])
        if name=='tactical_preview':return load('tactical_preview').preview(self.query('view',observer=a['observer']),a)
        if name=='budget':
            if a.get('master') is not True:raise ValueError('solo Master')
            return deepcopy(self.s.get('budgets',{}).get(a['actor']))
        if name=='player_json':return load('neutral_export').player(self.query('view',observer=a['observer']))
        if name=='player_html':return load('player_html').render(self.query('view',observer=a['observer']),a)
        return super().query(name,**a)
    def snapshot(self):return canonical({'version':VERSION,'config':self.config,'events':self.events,'state':self.s})
    @classmethod
    def restore(cls,text):
        r=strict_json(text)
        if r['version']==OLD_VERSION:
            old=TacticalScene.restore(text)
            obj=cls(**old.config);obj.s=deepcopy(old.s);obj.events=deepcopy(old.events);obj.receipts=deepcopy(old.receipts);return obj
        if r['version']!=VERSION:raise ValueError('versione')
        obj=cls(**r['config'])
        for e in r['events']:
            if e['id'] in obj.receipts:raise ValueError('evento duplicato')
            obj.apply(e['id'],e['op'],**e['args'])
        if canonical(obj.s)!=canonical(r['state']):raise ValueError('stato incoerente')
        return obj

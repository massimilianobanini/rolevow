"""V0.4D private additive scene. Explicit new APIs; 0.4B/C replay intact."""
from copy import deepcopy
from .scene_next import SceneNext,VERSION as C_VERSION
from .tactical_scene import TacticalScene,VERSION as B_VERSION,ident,flag
from .legacy import canonical
from .session_authority import strict_json
from .engine import load
from .elevation import mm
VERSION='PEE-tactical-0.4D-private'

class SceneCombat(SceneNext):
    def _mutate(self,s,op,a):
        if s.get('effects_ext',{}).get('effects') and any(e.get('geometry') for e in s['effects_ext']['effects'].values()):load('effect_geometry').guard(s,op,a)
        if op=='effect_geometry_attach':return load('effect_geometry').attach(self,s,a)
        if op=='combat_observe':
            r=super()._mutate(s,'observe_precise',{'id':a['id']});load('observation_cleanup').clean(s,a['id']);return r
        if op=='combat_observe_actor':return load('known_combat_geometry').record(s,a)
        if op=='combat_profile':
            c=load('combat_flow').layer(s)
            if c['pending']:raise ValueError('finestra pendente')
            new=load('adapter_tactical_profiles').config(s,a)
            if c['profile'] and c['profile']['ruleset']!=new['ruleset']:raise ValueError('cambio sistema richiede nuova scena/ricoordinamento')
            c['profile']=new;return deepcopy(new)
        if op=='combat_facts':
            c=load('combat_flow').layer(s)
            if not c['profile']:raise ValueError('profilo tattico mancante')
            c['facts'][a['id']]=load('adapter_tactical_profiles').facts(s,a);return True
        if op=='association_move':return load('coupled_movement').move(self,s,a)
        if op=='combat_move':return load('combat_flow').move(self,s,a)
        if op=='reaction_resolve':return load('combat_flow').resolve(s,a)
        if op=='reaction_cancel':
            c=load('combat_flow').layer(s)
            if not c['pending']:raise ValueError('nessuna finestra')
            ident(a['receipt']);c['pending']=None;return True
        if op in ('budget_reset','movement_reset') and s.get('combat_ext',{}).get('pending'):raise ValueError('risolvere la reazione prima di resettare il turno')
        if op in ('move','budget_move','move_observe') and (s.get('combat_ext',{}).get('profile') or s.get('combat_ext',{}).get('pending') or s.get('combat_ext',{}).get('associations') or s.get('effects_ext',{}).get('effects')):raise ValueError('usa combat_move per intercettare reazioni/effetti')
        if op in ('actor_geometry','association_set','association_remove'):
            c=load('combat_flow').layer(s);i=ident(a['id'])
            if op=='association_remove':del c['associations'][i];return True
            if op=='association_set':
                x,y=a['a'],a['b'];kind=a['kind'];s['actors'][x];s['actors'][y]
                if x==y or kind not in ('grapple','mount','carry','formation') or i in c['associations']:raise ValueError('relazione')
                if kind!='formation' and any({x,y}&{v['a'],v['b']} for v in c['associations'].values() if v['kind']!='formation'):raise ValueError('associazione fisica conflittuale')
                if kind!='formation':
                    from .combat_geometry import distance,default_metric
                    r=distance(s['grid'],s['actors'][x],s['actors'][y],default_metric(s['grid']))
                    if not r['contact']:raise ValueError('contatto geometrico necessario; associazione non automatica')
                c['associations'][i]={'a':x,'b':y,'kind':kind};return True
            actor=s['actors'][i];h=mm(a.get('body_m',actor['height']/1000));eye=mm(a.get('eye_m',actor['eye']/1000));fp=a.get('footprint',actor['footprint'])
            if not 0<eye<=h or not isinstance(fp,list) or not 1<=len(fp)<=64 or any(not isinstance(p,list) or len(p)!=2 or any(type(x) is not int or abs(x)>8 for x in p) for p in fp) or [0,0] not in fp or len(set(map(tuple,fp)))!=len(fp):raise ValueError('ingombro/postura')
            actor.update(height=h,eye=eye,footprint=deepcopy(fp))
            from .tactical_movement import valid
            for j,v in s['actors'].items():
                if not valid(s,v,tuple(v['at']),v['z'],j,'walk' if v['grounded'] else None):raise ValueError('postura/ingombro collide')
            return True
        if op=='barrier_effects':
            kind=a['kind']
            if kind not in ('walls','volumes'):raise ValueError('barriera')
            s[kind][a['id']]['effect_blocking']=flag(a,'blocks');return True
        if op in ('wall_set','volume_set'):
            kind='walls' if op=='wall_set' else 'volumes';old=s[kind].get(a['id'],{});p=old.get('effect_blocking');r=super()._mutate(s,op,a)
            if p is not None:s[kind][a['id']]['effect_blocking']=p
            return r
        if op in ('effect_add','effect_shift','effect_remove','effect_advance','effect_concentration_end','effect_turn','effect_announce','effect_forget'):
            m=load('persistent_effects')
            if op=='effect_announce':
                # Build from draft, never accept a caller-injected view.
                if 'view' in a:raise ValueError('vista fornita dal chiamante non ammessa')
                view=load('vision_profiles').view(s,a['observer']) if s.get('vision_ext') else load('fog_of_war').view(s,a['observer'])
                a={**a,'view':view}
            return m.mutate(s,op,a)
        return super()._mutate(s,op,a)
    def query(self,name,**a):
        if name=='aoe':
            if 'effect' in a:return self.query('effect_preview',**a)
            r=super().query(name,**a);r['basis']='compatibilità legacy V0.4B; non usare per risolvere incantesimi; usare effect_preview con dimensioni esplicite';return r
        if name=='cover_preview':return self.query('cover_combat',**a)
        if name=='view':
            v=super().query(name,**a)
            # Omit even empty key unless an explicit announcement exists for this observer.
            if self.s.get('effects_ext',{}).get('announcements',{}).get(a['observer']):v['effects']=load('persistent_effects').projected(self.s,a['observer'],v)
            return v
        if name in ('effect_preview','effect_map'):
            v=load('known_combat_geometry').project(self.s,a['observer'],self.query('view',observer=a['observer']));r=load('effect_preview').player(v,a)
            return r if name=='effect_preview' else load('effect_renderer').render(v,r,a)
        if name in ('effect_master','cover_combat','relation','flank','sneak_preview','facing','formation','threats','combat_pending','effect_state','ranged_proximity','attack_geometry','effect_channels'):
            if a.get('master') is not True:raise ValueError('solo Master')
            if name=='effect_channels':
                m=load('persistent_effects');i=a['actor'];self.s['actors'][i]
                return {'candidates':[{'effect':j,'tags':e.get('tags',[]),'inclusion':r} for j,e in sorted(self.s.get('effects_ext',{}).get('effects',{}).items()) if (r:=m.membership(self.s,e,i))!='excluded'],'basis':'tag e intersezioni; interpretazione ed eventuale modifica canali da adapter'}
            if name=='attack_geometry':return load('attack_geometry').preview(self.s,a)
            if name=='effect_master':return load('effect_preview').master(self.s,a)
            if name=='cover_combat':return load('creature_cover').sample(self.s,a['attacker'],a['target'],a.get('channel','projectiles'))
            if name=='relation':return load('combat_geometry').relation(self.s,a['attacker'],a['target'],a['reach_m'],a.get('metric') or (self.s.get('combat_ext',{}).get('profile') or {}).get('metric'),a.get('channel','solid'))
            if name=='flank':
                c=self.s.get('combat_ext',{});p=c.get('profile') or {};r=load('combat_geometry').flank(self.s,a['first'],a['second'],a['target'],a['reach_a_m'],a['reach_b_m'],a.get('metric') or p.get('metric'));r['optional_rule_enabled']=bool(p.get('flanking_enabled'))
                fs=c.get('facts',{});f,g=fs.get(a['first']),fs.get(a['second'])
                r['rule_candidate']=False if not r['optional_rule_enabled'] or not r['candidate'] else None if not f or not g else (a['second'] in f['allies'] and a['target'] in f['hostile_to'] and a['target'] in g['hostile_to'] and not f['incapacitated'] and not g['incapacitated'] and f['sees'].get(a['target']) is True and g['sees'].get(a['target']) is True)
                return r
            if name=='facing':return load('combat_geometry').facing(self.s,a['actor'],a['target'],a['heading_deg'],a.get('arc_deg',90))
            if name=='sneak_preview':return load('adapter_tactical_profiles').sneak(self.s,a)
            if name=='combat_pending':return deepcopy(self.s.get('combat_ext',{}).get('pending'))
            if name=='effect_state':return deepcopy(self.s.get('effects_ext',{}))
            if name in ('formation','threats','ranged_proximity'):
                return load('tactical_relationships').query(self.s,name,a)
        if name in ('known_threat_overlay','threat_map'):
            v=self.query('view',observer=a['observer']);r=load('tactical_relationships').player_overlay(v,a)
            return r if name=='known_threat_overlay' else load('effect_renderer').render(v,{'cells':[{'at':q,'inclusion':'included'} for q in r['cells']]},a)
        if name=='effects_map':return load('effect_renderer').render(self.query('view',observer=a['observer']),{'cells':[]},a)
        return super().query(name,**a)
    def snapshot(self):return canonical({'version':VERSION,'config':self.config,'events':self.events,'state':self.s})
    @classmethod
    def restore(cls,text):
        r=strict_json(text)
        if r['version'] in (B_VERSION,C_VERSION):
            old=SceneNext.restore(text);obj=cls(**old.config);obj.s=deepcopy(old.s);obj.events=deepcopy(old.events);obj.receipts=deepcopy(old.receipts);return obj
        if r['version']!=VERSION:raise ValueError('versione')
        obj=cls(**r['config'])
        for e in r['events']:
            if e['id'] in obj.receipts:raise ValueError('evento duplicato')
            obj.apply(e['id'],e['op'],**e['args'])
        if canonical(obj.s)!=canonical(r['state']):raise ValueError('stato incoerente')
        return obj

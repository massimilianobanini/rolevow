"""Fast Master synthetic projections; no live table, external state or payment."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'fast-master/TOOLS'))
import memory_view as m
import ruling_view as r
import combat_view as c
import improvise as i
import pace_view as p
import recovery_view as rec
import integration_view as x

def row(id,label,*,audience=None,provenance='confirmed',kind='npc',text='Blacksmith at the market'):
    return dict(id=id,kind=kind,label=label,aliases=[],text=text,provenance=provenance,
                audience=['*'] if audience is None else audience,status='open',source='fixture')
def projection():
    return dict(campaign='camp',revision='rev',records=[
        row('a','Mara'),row('secret','Secret witness',audience=['GM'],text='Hidden witness'),
        row('proposal','Proposed person',provenance='proposal')])
def meta():
    return dict(campaign='camp',session='session',system='test',edition='one',profile='base',runtime='v06',
                domains={'core':{'authority':'core','revision':'rev'},'integrita':{'authority':'ledger','revision':'a'}},pending=False)
CTX=dict(campaign='camp',revision='rev')
PRIVATE=dict(**CTX,private_master=True)
COMBAT=dict(**PRIVATE,encounter='fight')
def actor(label,hp):
    return dict(label=label,initiative=10,resources={'hp':{'value':hp,'max':20}},effects=[],reaction='unknown')
def candidate(id,flash,**kw):
    return dict(id=id,scene='town',difficulty='medium',kind='social',combat=False,tension_min=0,tension_max=4,requires=[],flash=flash,detail='DEFERRED DETAIL')|kw
def encounter(**kw):
    return dict(scene='town',difficulty='medium',tension=2,allow_combat=False,features=[],excluded_ids=[],seed=5)|kw

class FastMasterStress(unittest.TestCase):
    def test_memory_english_search_and_no_leak(self):
        data=projection();before=deepcopy(data)
        found=m.query(data,**CTX,term='What was the blacksmith called?',mode='flex')
        self.assertEqual([v['label'] for v in found['records']],['Mara'])
        self.assertNotIn('secret',str(m.query(data,**CTX)).lower())
        self.assertNotIn('id',found['records'][0])
        self.assertEqual(m.query(data,**CTX,term='blacksmth',mode='flex')['records'][0]['match'],'possible-typo')
        self.assertEqual(m.query(data,**CTX,term='Hidden witness',mode='flex')['records'],[])
        self.assertEqual(len(m.query(data,**PRIVATE)['records']),3)
        with self.assertRaises(m.Invalid):m.query(data,campaign='camp',revision='stale')
        self.assertEqual(data,before)
    def test_rule_edition_and_ambiguity(self):
        base=dict(id='r1',key='dash',scope='chase',decision='Table ruling',status='provisional',review='pending',source='table',system='dnd',edition='2014',profile='base',event='e1')
        data=dict(**CTX,records=[base,base|dict(id='r2',edition='2024',decision='Other edition'),base|dict(id='r3')])
        q=dict(**PRIVATE,system='dnd',edition='2014',profile='base',key='dash',scope='chase')
        out=r.query(data,**q)
        self.assertTrue(out['ambiguous']);self.assertEqual(len(out['records']),2)
        with self.assertRaises(m.Invalid):r.query(data,**(q|dict(private_master=False)))
    def test_combat_pending_and_arithmetic(self):
        data=dict(**CTX,encounter='fight',round=1,order=['a','b'],current='a',pending=['reaction'],actors={'a':actor('Hero',10),'b':actor('Guard',15)})
        self.assertEqual(c.next_turn(data,**COMBAT)['status'],'blocked')
        with self.assertRaises(m.Invalid):c.resource_delta(data,'a','hp',-3,**COMBAT)
        data['pending']=[];before=deepcopy(data)
        self.assertEqual(c.resource_delta(data,'a','hp',-3,**COMBAT)['after'],7)
        with self.assertRaises(m.Invalid):c.resource_delta(data,'a','hp',-11,**COMBAT)
        self.assertEqual(c.next_turn(data,**COMBAT)['to'],'b')
        self.assertEqual(data,before)
        self.assertEqual(c.encounter_budget([dict(id='g',count=3,weight=4)],10,additive_model=True,private_master=True)['total'],12)
    def test_catalog_48_and_filter_exhaustion(self):
        rows=i.load_catalog();self.assertEqual(len(rows),48)
        self.assertTrue(all('Nome originale' not in a['detail'] for a in rows))
        req=dict(kind='name',setting='fantasy',tone='neutral',features=[],used_labels=[],exclude_labels=[],count=10,seed=1)
        res=i.propose(req)
        self.assertFalse(res['committed'])
        self.assertEqual(len({v['label'] for v in res['proposals']}),len(res['proposals']))
        self.assertEqual(i.propose(req|dict(used_labels=[v['label'] for v in res['proposals']]))['proposals'],[])
        self.assertEqual(i.quote(150,3,'coins')['total'],450)
    def test_encounter_exclusions_over_512_seeds(self):
        rows=[candidate('a','A merchant needs help.'),candidate('b','  A MERCHANT needs help. '),
              candidate('combat','A fight begins.',kind='combat',combat=True),candidate('locked','A gate opens.',requires=['key']),candidate('other','A river floods.',scene='river'),candidate('tense','A bell rings.',tension_min=3)]
        before=deepcopy(rows)
        for seed in range(512):
            out=i.draw_encounter(encounter(seed=seed),rows)
            self.assertEqual(out['proposal']['id'],'a')
            self.assertNotIn('DEFERRED',str(out))
            self.assertFalse(out['committed'])
            self.assertEqual(i.draw_encounter(encounter(seed=seed,excluded_ids=['a']),rows)['status'],'no_match')
        self.assertEqual(rows,before)
        with self.assertRaises(m.Invalid):i.draw_encounter(encounter(),[candidate('long','word '*31)])
    def test_time_and_spotlight(self):
        data=dict(**CTX,remaining=10,reserve=3,pending=True,options=[dict(id='o',label='End scene',estimate=5,safe=True)])
        self.assertEqual(p.time_plan(data,**PRIVATE)['status'],'decision-pending')
        self.assertEqual(p.time_plan(data|dict(pending=False),**PRIVATE)['status'],'candidate')
        s=dict(**CTX,window='scene',actors=[dict(id='a',label='A',present=True,willing=True,count=1),dict(id='b',label='B',present=True,willing=None,count=0)])
        self.assertEqual(p.spotlight(s,**PRIVATE)['status'],'observations-incomplete')
    def test_recovery_transitive_dependencies(self):
        data=dict(**CTX,complete=True,pending=False,events=[dict(id='a',label='Initial event',depends_on=[]),dict(id='b',label='Dependent',depends_on=['a']),dict(id='c',label='Further',depends_on=['b']),dict(id='d',label='Independent',depends_on=[])])
        out=rec.impact(data,'a',**PRIVATE)
        self.assertEqual([v['id'] for v in out['downstream']],['b','c'])
        self.assertFalse(out['committed'])
    def test_brief_revision_and_recipient_filter(self):
        data=projection();current=meta();before=deepcopy(data)
        self.assertEqual(x.recap(data,['a','secret','proposal'],**CTX),x.recap(data,['a','unknown'],**CTX))
        selection={'npcs':['a','secret']}
        out=x.session_brief(data,selection,basis=current,current=current,source_domain='core',private_master=True)
        self.assertEqual(out['status'],'ready-for-review')
        modified=deepcopy(current);modified['domains']['integrita']['revision']='b'
        deps={'a':['core'],'secret':['core','integrita']}
        out=x.refresh_brief(data,selection,deps,basis=current,current=modified,source_domain='core',private_master=True)
        self.assertEqual(out['withheld_ids'],['secret']);self.assertEqual([v['id'] for v in out['records']],['a'])
        stale=deepcopy(current);stale['domains']['core']['revision']='new'
        self.assertEqual(x.session_brief(data,selection,basis=current,current=stale,source_domain='core',private_master=True)['records'],[])
        self.assertEqual(data,before)

"""Deterministic candidate checks, not independent LLM or human tests."""
import copy,json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for p in ('library','modules/integrita','fast-master/TOOLS'):sys.path.insert(0,str(ROOT/p))
import rules_lookup as rules
import checkpoint as cp
import memory_view as mem
from engine import Journal
from test_integrita import init,event,resource
ED='Blades in the Dark / 2017 base / SRD'
PROFILE='blades-in-the-dark'

class Mechanics(unittest.TestCase):
    def lookup(self,e,**kw):return rules.lookup_mechanics(PROFILE,e,expected_edition=ED,scope_confirmed=True,**kw)
    def review(self,e,c):return rules.review_blades_window(e,c,expected_edition=ED,scope_confirmed=True)
    def test_selective_with_dependencies(self):
        rows=self.lookup('score_obstacle')['records'];self.assertEqual({r['id'] for r in rows},{'FB-01','FB-02','FB-03','UX-01'})
        self.assertTrue(all(r['kind'] in ('SRD_SUMMARY','PRODUCT_GUIDANCE') for r in rows))
    def test_missing_event(self):self.assertEqual(self.lookup('unknown_event')['status'],'NOT_FOUND')
    def test_scope_and_edition(self):
        for edition,scope in [(ED,False),('other',True)]:
            with self.assertRaises(ValueError):rules.lookup_mechanics(PROFILE,'score_obstacle',expected_edition=edition,scope_confirmed=scope)
        self.assertEqual(rules.lookup_mechanics('dnd_2014','score_obstacle',expected_edition='D&D 2014 / SRD 5.1',scope_confirmed=True)['status'],'NOT_AVAILABLE')
    def test_tamper(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'library').mkdir();shutil.copy(ROOT/'library/RULES-INDEX.json',p/'library');shutil.copytree(ROOT/'adapters/blades-in-the-dark',p/'adapters/blades-in-the-dark')
            m=p/'adapters/blades-in-the-dark/MECHANICS.json';m.write_text(m.read_text()+' ')
            with self.assertRaises(ValueError):self.lookup('score_obstacle',root=p)
    def test_tutor(self):
        c={'phase':'score','relevant':True,'beginner':True,'taught':False}
        self.assertEqual(self.review('score_obstacle',c)['status'],'OFFER_HELP')
        for k,v in [('phase','downtime'),('relevant',False),('beginner',False),('taught',True)]:self.assertEqual(self.review('score_obstacle',{**c,k:v})['status'],'NO_AUTOMATIC_PROMPT')
    def test_tutor_incomplete_and_explicit_help(self):
        c={'phase':'score','relevant':True,'beginner':True,'taught':True}
        self.assertEqual(self.review('score_obstacle',{**c,'needs_help':True})['status'],'OFFER_HELP')
        self.assertEqual(self.review('score_obstacle',{**c,'beginner':False,'needs_help':True})['status'],'OFFER_HELP')
        self.assertEqual(self.review('score_obstacle',{k:v for k,v in c.items() if k!='taught'})['status'],'REVIEW_REQUIRED')
        self.assertEqual(self.review('score_obstacle',{**c,'needs_help':'yes'})['status'],'REVIEW_REQUIRED')
        self.assertEqual(self.review('score_obstacle',{**c,'relevant':False,'needs_help':True})['status'],'NO_AUTOMATIC_PROMPT')
        self.assertEqual(self.review('score_obstacle',{**c,'phase':'downtime','needs_help':True})['status'],'NO_AUTOMATIC_PROMPT')
    def test_flashback(self):
        c={'contradicts_established':False,'cost_confirmed':True,'player_consented':True}
        self.assertEqual(self.review('flashback_requested',c)['status'],'REVIEW_WITH_ADAPTER')
        for k,v in [('contradicts_established',True),('cost_confirmed',False),('player_consented',False)]:self.assertEqual(self.review('flashback_requested',{**c,k:v})['status'],'STOP')
    def test_bonuses_and_source(self):
        c={k:True for k in ('goal_confirmed','action_confirmed','position_confirmed','effect_confirmed','pool_confirmed','dice_source_confirmed','push_bonus')};c['devils_bargain_bonus']=False
        r=self.review('action_roll_pending',c);self.assertEqual(r['status'],'REVIEW_WITH_ADAPTER');self.assertFalse(r['applied']);self.assertFalse(r['roll_generated'])
        for k,v in [('devils_bargain_bonus',True),('dice_source_confirmed',False),('effect_confirmed',False),('push_bonus',None)]:self.assertEqual(self.review('action_roll_pending',{**c,k:v})['status'],'STOP')
    def test_resistance(self):
        c={'already_resisted':False,'consequence_confirmed':True,'gm_adjudicated':True,'player_consented':True,'dice_source_confirmed':True}
        self.assertEqual(self.review('resistance_pending',c)['status'],'REVIEW_WITH_ADAPTER')
        self.assertEqual(self.review('resistance_pending',{**c,'already_resisted':True})['status'],'STOP')

class Checkpoints(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.addCleanup(self.d.cleanup);self.p=Path(self.d.name);self.j=init();self.c={'campaign':'campaign','system':'system/edition','edition':'ed1','scene':'Door','location':'Tower','fiction_time':'evening','notes':'private','pending':None}
    def write(self,**kw):return cp.write_checkpoint(self.p,self.j.snapshot(),self.c,authorized=True,**kw)
    def read(self,x,**kw):return cp.load_checkpoint(self.p,x,authorized=True,**kw)
    def test_full_and_retry(self):
        a=self.write();b=self.write();self.assertTrue(a['created']);self.assertFalse(b['created']);self.assertEqual(a['checkpoint_id'],b['checkpoint_id']);self.assertEqual(self.read(a['checkpoint_id'])['snapshot'],self.j.snapshot())
    def test_incremental_replay(self):
        a=self.write();e=event(self.j,[resource(-2)]);self.j.commit(e,authorized=True);b=self.write(parent_id=a['checkpoint_id']);self.assertEqual(b['kind'],'PATCH');r=self.read(b['checkpoint_id']);self.assertEqual(r['snapshot'],self.j.snapshot());self.assertEqual(r['verified_chain_length'],2);self.assertTrue(Journal.restore(r['snapshot']).commit(e,authorized=True)['duplicate'])
        self.assertTrue((self.p/('checkpoint_'+a['checkpoint_id']+'.json')).is_file())
    def test_context_pending(self):
        a=self.write();self.c['pending']={'action_id':'a1','phase':'choice','owner':'one','decision':'not decided'};b=self.write(parent_id=a['checkpoint_id']);self.assertEqual(self.read(b['checkpoint_id'])['context'],self.c)
    def test_consolidation(self):
        a=self.write();self.j.commit(event(self.j,[resource(-1)]),authorized=True);b=self.write(parent_id=a['checkpoint_id']);c=self.write(parent_id=b['checkpoint_id'],full=True);r=self.read(c['checkpoint_id']);self.assertEqual(r['verified_chain_length'],1);self.assertFalse(r['earlier_history_verified']);self.assertEqual(len(list(self.p.glob('*.json'))),3)
    def test_bad_parent(self):
        a=self.write();self.j.commit(event(self.j,[resource(-1)]),authorized=True);b=self.write(parent_id=a['checkpoint_id']);p=self.p/('checkpoint_'+a['checkpoint_id']+'.json');p.unlink()
        with self.assertRaises(OSError):self.read(b['checkpoint_id'])
    def test_tamper(self):
        a=self.write();p=self.p/('checkpoint_'+a['checkpoint_id']+'.json');raw=json.loads(p.read_bytes());raw['body']['context']['notes']='changed';p.write_text(json.dumps(raw))
        with self.assertRaises(ValueError):self.read(a['checkpoint_id'])
    def test_identity(self):
        a=self.write();self.c['edition']='ed2'
        with self.assertRaises(ValueError):self.write(parent_id=a['checkpoint_id'])
        with self.assertRaises(ValueError):self.read(a['checkpoint_id'],expected_edition='wrong')
    def test_revision_lock(self):
        a=self.write()
        with self.assertRaises(ValueError):self.read(a['checkpoint_id'],expected_revision_lock='a'*40)
        locked=Journal('campaign','system/edition',{'A':{'owner':'one','label':'A','resources':{}}},turn='A',revision_lock='a'*40)
        b=cp.write_checkpoint(self.p,locked.snapshot(),self.c,authorized=True)
        self.assertEqual(self.read(b['checkpoint_id'],expected_revision_lock='a'*40)['snapshot'],locked.snapshot())
        for lock in ('b'*40,'bad',True):
            with self.assertRaises(ValueError):self.read(b['checkpoint_id'],expected_revision_lock=lock)
    def test_regression_rejected(self):
        self.j.commit(event(self.j,[resource(-1)]),authorized=True);a=self.write();self.j=init()
        with self.assertRaises(ValueError):self.write(parent_id=a['checkpoint_id'])
    def test_access(self):
        a=self.write()
        with self.assertRaises(ValueError):cp.load_checkpoint(self.p,a['checkpoint_id'])
        with self.assertRaises(ValueError):cp.write_checkpoint(self.p,self.j.snapshot(),self.c)
        with self.assertRaises(ValueError):self.read('../other')
    def test_rng_retry_after_resume(self):
        args=dict(event_id='rollEvent',roll_id='rollOne',actor='A',sides=6,count=2,source='OS_RANDOM',audience=['one'],base=0,authorized=True,consent=True)
        r=self.j.record_roll(**args);a=self.write();k=Journal.restore(self.read(a['checkpoint_id'])['snapshot']);rr=k.record_roll(**args);self.assertTrue(rr['duplicate']);self.assertEqual(r['roll'],rr['roll'])

class Statements(unittest.TestCase):
    def rows(self):
        def row(i,kind,prov,audience,text):return dict(id=i,kind=kind,label=i,aliases=[],text=text,provenance=prov,audience=audience,status='none',source='scene1')
        return {'campaign':'c','revision':'r1','records':[row('statement','statement','reported',['one'],'The mother points north'),row('truth','knowledge','confirmed',[],'The beast is south'),row('motive','knowledge','belief',[],'Protect her son'),row('choice','decision','confirmed',['one'],'Chooses to follow the trail')]}
    def test_player_filtered(self):
        p=self.rows();r=mem.query(p,campaign='c',revision='r1',viewer='one');self.assertEqual(len(r['records']),2);self.assertEqual(r['records'][0]['provenance'],'reported');self.assertNotIn('south',json.dumps(r));self.assertNotIn('son',json.dumps(r));self.assertNotIn('source',r['records'][0]);self.assertEqual(len(mem.query(p,campaign='c',revision='r1',private_master=True)['records']),4)
    def test_statement_not_fact(self):
        p=self.rows();p['records'][0]['provenance']='confirmed'
        with self.assertRaises(mem.Invalid):mem.validate(p)
    def test_no_new_bootstrap_tool(self):
        s=(ROOT/'BOOTSTRAP.md').read_text();self.assertNotIn('MECHANICS.json',s);self.assertNotIn('checkpoint.py',s)

if __name__=='__main__':unittest.main()

"""Original synthetic fixtures: no claim of RAW or agentic performance."""
import copy,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
for p in ('modules/integrita','library'):sys.path.insert(0,str(ROOT/p))
from engine import Journal,digest
from checkpoint import write_checkpoint,load_checkpoint,review_resume
from rules_lookup import review_blades_window
ED='Blades in the Dark / 2017 base / SRD'
SYSTEM='blades-in-the-dark'
def fixture():
    a=lambda owner:{'owner':owner,'label':'PG','resources':{'stress':{'value':0,'max':9},'other':{'value':1,'max':2}}}
    return Journal('campaign',SYSTEM,{'A':a('one'),'B':a('one'),'C':a('two')},facts={'known':{'text':'Una porta aperta','audience':['*']},'other':{'text':'Un passaggio','audience':['*']},'secret':{'text':'Segreto','audience':[]}},knowledge={'A':['known'],'B':['other']},turn='A')
def event(j,eid,changes):return {'id':eid,'base':j.revision,'kind':'adjudication','actor':None,'owner':None,'reason':'fixture autorizzata','changes':changes}
def roll(j,**kw):
    args=dict(event_id='rollEvent',roll_id='R1',actor='A',sides=6,count=2,source='PLAYER_REPORTED',audience=['one'],base=0,results=[3,5],authorized=True,consent=True);args.update(kw);return j.record_roll(**args)
def ctx(pending=None):return {'campaign':'campaign','system':SYSTEM,'edition':ED,'scene':'porta','location':'quartiere','fiction_time':'sera','notes':'privato','pending':pending}
def pending(phase='roll',**kw):
    p=dict(action_id='A1',phase=phase,owner='one',decision='decisione da verificare',actor='A',roll_id='R1',commit_event_id=None,commit_fingerprint=None);p.update(kw);return p
class Projection(unittest.TestCase):
    def setUp(self):self.j=fixture()
    def view(self,**kw):return self.j.decision_view('one','A',authorized=True,**kw)
    def test_select_known_not_all_owner_facts(self):
        v=self.view(fact_ids=['known','other','secret','missing'],resource_keys=['stress']);self.assertEqual(v['facts'],{'known':'Una porta aperta'});self.assertEqual(set(v['resources']),{'stress'})
    def test_no_hidden_or_unrequested_ids(self):
        self.assertEqual(self.view(fact_ids=['secret']),self.view(fact_ids=['unknown']));self.assertEqual(self.view(),self.view(fact_ids=['other']))
    def test_hidden_update_does_not_change_revision(self):
        a=self.view(fact_ids=['known','secret']);self.j.commit(event(self.j,'secretChange',[{'op':'fact','key':'newSecret','text':'altro','audience':[]}]),authorized=True);self.assertEqual(a,self.view(fact_ids=['known','secret']))
    def test_no_mutation(self):
        before=self.j.snapshot();v=self.view(resource_keys=['stress']);v['resources']['stress']['value']=9;self.assertEqual(before,self.j.snapshot())
    def test_owner_and_authorization(self):
        for owner,actor,auth in [('two','A',True),('one','A',False),('one','C',True)]:
            with self.assertRaises(ValueError):self.j.decision_view(owner,actor,authorized=auth)
    def test_strict_ids(self):
        for ids in ['known',['known','known'],[True],['k'+str(i) for i in range(33)]]:
            with self.assertRaises(ValueError):self.view(fact_ids=ids)
    def test_exact_actor_and_audience_roll(self):
        roll(self.j);roll(self.j,event_id='e2',roll_id='R2',actor='B',base=1);roll(self.j,event_id='e3',roll_id='R3',base=2,audience=[]);v=self.view(roll_ids=['R1','R2','R3']);self.assertEqual(set(v['rolls']),{'R1'});self.assertEqual(v['rolls']['R1']['results'],[3,5])
    def test_known_audience_both_required(self):
        # Legacy initial knowledge may contain an ID no longer allowed: projection must filter it.
        snap=self.j.snapshot();snap['data']['initial']['knowledge']['A'].append('secret');snap['checksum']=digest(snap['data']);self.j=Journal.restore(snap);self.assertEqual(self.view(fact_ids=['secret'])['facts'],{})
    def test_conditions_own_active_visible_only(self):
        def cond(k,actor,active,audience):return {'op':'condition','key':k,'value':{'actor':actor,'label':k,'expires':None,'active':active,'audience':audience}}
        self.j.commit(event(self.j,'conditions',[cond('active','A',True,['one']),cond('inactive','A',False,['one']),cond('hidden','A',True,[]),cond('otherActor','B',True,['one'])]),authorized=True)
        self.assertEqual(self.view(condition_ids=['active','inactive','hidden','otherActor'])['conditions'],{'active':'active'})
    def test_projection_order_deterministic(self):
        self.assertEqual(self.view(resource_keys=['other','stress']),self.view(resource_keys=['stress','other']))
    def test_persistent_after_restore(self):
        roll(self.j);a=self.view(roll_ids=['R1'],fact_ids=['known']);self.j=Journal.restore(self.j.snapshot());self.assertEqual(a,self.view(roll_ids=['R1'],fact_ids=['known']))
class Locale(unittest.TestCase):
    def restored(self,source='PLAYER_REPORTED'):
        j=fixture();kw={'source':source,'results':None} if source=='OS_RANDOM' else {};roll(j,**kw);s=j.snapshot();s['data']['events'][0]['reason']='tiro registrato con fonte dichiarata';s['checksum']=digest(s['data']);return Journal.restore(s),kw
    def test_reported_retry(self):
        j,kw=self.restored();s=j.snapshot();self.assertTrue(roll(j,**kw)['duplicate']);self.assertEqual(s,j.snapshot())
    def test_os_retry_no_rng(self):
        j,kw=self.restored('OS_RANDOM');s=j.snapshot();
        with patch('engine.secrets.randbelow',side_effect=AssertionError('unexpected RNG')):self.assertTrue(roll(j,**kw)['duplicate'])
        self.assertEqual(s,j.snapshot())
    def test_conflicting_request_rejected(self):
        j,_=self.restored();s=j.snapshot()
        for kw in [dict(results=[4,5]),dict(base=1),dict(actor='B'),dict(audience=[]),dict(consent=False),dict(authorized=False),dict(roll_id='other')]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):roll(j,**kw)
            self.assertEqual(s,j.snapshot())
    def test_history_corruption_rejected(self):
        j,_=self.restored();j._events[0]['reason']='changed'
        with self.assertRaises(ValueError):roll(j)
class Recovery(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.j=fixture()
    def save(self,c,**kw):return write_checkpoint(self.tmp.name,self.j.snapshot(),c,authorized=True,**kw)['checkpoint_id']
    def review(self,cid,**kw):return review_resume(self.tmp.name,cid,expected_campaign='campaign',expected_system=SYSTEM,expected_edition=ED,authorized=True,**kw)
    def test_unknown_head(self):
        cid=self.save(ctx());self.assertEqual(self.review(cid)['status'],'WORKING_HEAD_UNKNOWN')
    def test_verified_match(self):
        c=ctx();cid=self.save(c);r=self.review(cid,working_snapshot=self.j.snapshot(),working_context=c);self.assertEqual(r['status'],'VERIFIED_MATCH');self.assertFalse(r['automatic_resume'])
    def test_context_only_unsaved(self):
        c=ctx();cid=self.save(c);self.assertEqual(self.review(cid,working_snapshot=self.j.snapshot(),working_context={**c,'scene':'altra'})['status'],'UNSAVED_CONTEXT')
    def test_unsaved_events(self):
        c=ctx();cid=self.save(c);roll(self.j);self.assertEqual(self.review(cid,working_snapshot=self.j.snapshot(),working_context=c)['status'],'UNSAVED_EVENTS')
    def test_branch_conflict(self):
        c=ctx();s=self.j.snapshot();roll(self.j);cid=self.save(c);self.j=Journal.restore(s);roll(self.j,results=[1,2]);self.assertEqual(self.review(cid,working_snapshot=self.j.snapshot(),working_context=c)['status'],'CONFLICT')
    def test_legacy_pending(self):
        p={k:pending()[k] for k in ('action_id','owner','decision','phase')};cid=self.save(ctx(p));self.assertEqual(self.review(cid)['pending_status'],'LEGACY_REVIEW_REQUIRED')
    def test_missing_roll_then_patch_recovery(self):
        p=pending();a=self.save(ctx(p));self.assertEqual(self.review(a)['pending_status'],'REVIEW_ROLL');roll(self.j);b=self.save(ctx(p),parent_id=a);self.assertEqual(self.review(b)['pending_status'],'ROLL_ALREADY_RECORDED');r=load_checkpoint(self.tmp.name,b,authorized=True);self.assertEqual(r['snapshot'],self.j.snapshot());self.assertEqual(r['verified_chain_length'],2)
    def test_resolution_after_new_roll_patch(self):
        a=self.save(ctx(pending()));roll(self.j);b=self.save(ctx(pending('resolution')),parent_id=a);self.assertEqual(self.review(b)['pending_status'],'REVIEW_RESOLUTION')
    def test_event_fingerprint_and_retry(self):
        roll(self.j);e=event(self.j,'cost',[{'op':'resource','actor':'A','key':'stress','delta':1}]);p=pending('commit',commit_event_id='cost',commit_fingerprint=digest(e));a=self.save(ctx(p));self.assertEqual(self.review(a)['pending_status'],'REVIEW_COMMIT');self.j.commit(e,authorized=True);b=self.save(ctx(p),parent_id=a);self.assertEqual(self.review(b)['pending_status'],'EVENT_ALREADY_COMMITTED');k=Journal.restore(load_checkpoint(self.tmp.name,b,authorized=True)['snapshot']);self.assertTrue(k.commit(e,authorized=True)['duplicate']);self.assertEqual(k.player_view('one')['actors']['A']['resources']['stress']['value'],1)
    def test_invalid_pending(self):
        for p in [pending(owner='two'),pending(actor='C'),pending('resolution'),pending('commit'),pending(roll_id=None),pending('choice'),pending('roll',commit_event_id='e',commit_fingerprint='a'*64)]:
            with self.subTest(p=p),self.assertRaises(ValueError):self.save(ctx(p))
    def test_wrong_actor_roll_and_conflicting_event(self):
        roll(self.j,actor='B');
        with self.assertRaises(ValueError):self.save(ctx(pending()))
        e=event(self.j,'cost',[{'op':'resource','actor':'A','key':'stress','delta':1}]);self.j.commit(e,authorized=True)
        with self.assertRaises(ValueError):self.save(ctx(pending('commit',roll_id=None,commit_event_id='cost',commit_fingerprint='f'*64)))
    def test_no_roll_commit(self):
        e=event(self.j,'cost',[{'op':'resource','actor':'A','key':'stress','delta':1}]);p=pending('commit',roll_id=None,commit_event_id='cost',commit_fingerprint=digest(e));a=self.save(ctx(p));self.assertEqual(self.review(a)['pending_status'],'REVIEW_COMMIT')
    def test_receipt_not_an_effect_event(self):
        roll(self.j);e=self.j.snapshot()['data']['events'][0];p=pending('commit',commit_event_id=e['id'],commit_fingerprint=digest(e));
        with self.assertRaises(ValueError):self.save(ctx(p))
    def test_identity_and_missing_working_context(self):
        cid=self.save(ctx());
        with self.assertRaises(ValueError):self.review(cid,working_snapshot=self.j.snapshot())
        with self.assertRaises(ValueError):review_resume(self.tmp.name,cid,expected_campaign='other',expected_system=SYSTEM,expected_edition=ED,authorized=True)
class Pilot(unittest.TestCase):
    def test_blades_advisory_separate_from_roll_and_commit(self):
        j=fixture();before=j.snapshot();c=dict(goal_confirmed=True,action_confirmed=True,position_confirmed=True,effect_confirmed=True,pool_confirmed=True,push_bonus=False,devils_bargain_bonus=True,dice_source_confirmed=True)
        r=review_blades_window('action_roll_pending',c,expected_edition=ED,scope_confirmed=True);self.assertEqual(r['status'],'REVIEW_WITH_ADAPTER');self.assertFalse(r['roll_generated']);self.assertEqual(j.snapshot(),before)
        self.assertEqual(review_blades_window('action_roll_pending',{**c,'push_bonus':True},expected_edition=ED,scope_confirmed=True)['status'],'STOP')
        roll(j);s=j.snapshot();self.assertTrue(roll(j)['duplicate']);self.assertEqual(j.snapshot(),s)
    def test_flashback_and_resistance_windows(self):
        kw=dict(expected_edition=ED,scope_confirmed=True);j=fixture();s=j.snapshot()
        for c in [dict(contradicts_established=True,cost_confirmed=True,player_consented=True),dict(contradicts_established=False,cost_confirmed=False,player_consented=True),dict(contradicts_established=False,cost_confirmed=True,player_consented=False)]:
            self.assertEqual(review_blades_window('flashback_requested',c,**kw)['status'],'STOP')
        self.assertEqual(review_blades_window('flashback_requested',dict(contradicts_established=False,cost_confirmed=True,player_consented=True),**kw)['status'],'REVIEW_WITH_ADAPTER')
        c=dict(already_resisted=False,consequence_confirmed=True,gm_adjudicated=True,player_consented=True,dice_source_confirmed=True)
        self.assertEqual(review_blades_window('resistance_pending',c,**kw)['status'],'REVIEW_WITH_ADAPTER');self.assertEqual(review_blades_window('resistance_pending',{**c,'already_resisted':True},**kw)['status'],'STOP');self.assertEqual(j.snapshot(),s)
if __name__=='__main__':unittest.main()

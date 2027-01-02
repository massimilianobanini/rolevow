import sys, unittest, copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'modules/integrita'))
from engine import Journal

def thread(due=None,trigger=None,certainty='CANON',status='ACTIVE'):
    return dict(text='Piano riservato',audience=[],certainty=certainty,status=status,trigger=trigger,due=due)

def journal():
    return Journal('world','original',{'A':{'owner':'one','label':'A','resources':{}},'F':{'owner':'gm','label':'F','resources':{'water':{'value':2,'max':2}}}},clock=2,clock_unit='giorni',threads={'future':thread(4),'ready':thread(2),'conditional':thread(2,'Ponte accessibile'),'idea':thread(1,certainty='CANDIDATE'),'closed':thread(1,status='RESOLVED'),'discarded':thread(1,certainty='CANDIDATE',status='DISCARDED'),'open':thread(),'dormant':thread(1,status='DORMANT')},facts={'bridge_destroyed':{'text':'Il ponte è crollato al giorno 1.','audience':['*']}})

def event(j,eid,changes):
    return dict(id=eid,base=j.revision,kind='adjudication',actor=None,owner=None,reason='Causa confermata dal Master',changes=changes)

class ReviewWorld(unittest.TestCase):
    def test_selected_classification(self):
        j=journal();before=j.snapshot();ids=['future','ready','conditional','idea','closed','discarded','open','dormant','absent'];r=j.review_world_threads(ids,authorized=True)
        self.assertEqual([x['review'] for x in r['threads']],['WAIT_TIME','REVIEW_DUE','REVIEW_TRIGGER','REVIEW_CANDIDATE','CLOSED','CLOSED','UNSCHEDULED','REVIEW_DUE','UNKNOWN']);self.assertEqual(j.snapshot(),before)
        self.assertEqual(j.review_world_threads([],authorized=True)['threads'],[])
    def test_authority_and_bounds(self):
        j=journal();before=j.snapshot()
        for ids,auth in [(['ready'],False),(['ready'],1),(['ready','ready'],True),(['x']*33,True),('ready',True),([{}],True),(['bad id'],True)]:
            with self.subTest(ids=ids,auth=auth), self.assertRaises(ValueError):j.review_world_threads(ids,authorized=auth)
        self.assertEqual(j.snapshot(),before)
    def test_clock_only_changes_on_commit(self):
        j=journal();before=j.snapshot();r=j.review_world_threads(['future'],authorized=True)
        for _ in range(10):self.assertEqual(j.review_world_threads(['future'],authorized=True),r)
        self.assertEqual(j.snapshot(),before)
        e=event(j,'jump',[{'op':'clock','value':4}]);j.commit(e,authorized=True);after=j.snapshot();self.assertEqual(j.review_world_threads(['future'],authorized=True)['threads'][0]['review'],'REVIEW_DUE');self.assertTrue(j.commit(e,authorized=True)['duplicate']);self.assertEqual(j.snapshot(),after)
    def test_trigger_does_not_fire(self):
        j=journal();j.commit(event(j,'jump',[{'op':'clock','value':50}]),authorized=True)
        before=j.snapshot();r=j.review_world_threads(['conditional','idea'],authorized=True)
        self.assertEqual([x['review'] for x in r['threads']],['REVIEW_TRIGGER','REVIEW_CANDIDATE']);self.assertEqual(j.snapshot(),before)
    def test_conflicting_spend_atomic_and_replay(self):
        j=journal();t=thread(2,status='RESOLVED');e=event(j,'first',[{'op':'resource','actor':'F','key':'water','delta':-2},{'op':'thread','key':'ready','value':t}]);j.commit(e,authorized=True);after=j.snapshot();k=Journal.restore(after)
        self.assertTrue(k.commit(e,authorized=True)['duplicate']);self.assertEqual(k.snapshot(),after)
        with self.assertRaises(ValueError):k.commit(event(k,'second',[{'op':'resource','actor':'F','key':'water','delta':-1},{'op':'thread','key':'future','value':t}]),authorized=True)
        self.assertEqual(k.snapshot(),after);self.assertEqual(k.review_world_threads(['ready'],authorized=True)['threads'][0]['review'],'CLOSED')
    def test_negative_history_preserved(self):
        j=journal();before=j.snapshot()
        with self.assertRaises(ValueError):j.commit(event(j,'overwrite',[{'op':'fact','key':'bridge_destroyed','text':'Il ponte non è mai crollato.','audience':['*']}]),authorized=True)
        self.assertEqual(j.snapshot(),before)
        j.commit(event(j,'repair',[{'op':'clock','value':5},{'op':'fact','key':'bridge_repaired','text':'Il ponte crollato al giorno 1 è stato riparato al giorno 5.','audience':['*']}]),authorized=True)
        k=Journal.restore(j.snapshot());self.assertEqual(k.player_view('one')['facts']['bridge_destroyed'],'Il ponte è crollato al giorno 1.');self.assertIn('bridge_repaired',k.player_view('one')['facts'])
    def test_private_projection_copy(self):
        j=journal();before=j.snapshot();r=j.review_world_threads(['conditional'],authorized=True);r['threads'][0]['thread']['text']='manomesso';self.assertEqual(j.snapshot(),before);self.assertNotIn('conditional',j.player_view('one')['threads']);self.assertEqual(j.review_world_threads(['conditional'],authorized=True)['threads'][0]['thread']['text'],'Piano riservato')

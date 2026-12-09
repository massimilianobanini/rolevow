"""Synthetic state/adapter fixtures, not a model or actual-play evaluation."""
import json,sys,unittest,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'modules/integrita'))
from engine import Journal
from vault import pack,unpack,audit


def actor(owner,hp=10):return {'owner':owner,'label':'Personaggio','resources':{'hp':{'value':hp,'max':hp},'uses':{'value':3,'max':3}}}
def event(j,id,changes,kind='adjudication',a=None,owner=None):return {'id':id,'base':j.revision,'kind':kind,'actor':a,'owner':owner,'reason':'esito fixture confermato','changes':changes}
def apply(j,id,changes):return j.commit(event(j,id,changes),authorized=True)

class CampaignStress(unittest.TestCase):
    def test_delayed_consequence_and_knowledge(self):
        # Master-confirmed world changes, not simulated GM choices.
        j=Journal('c','original',{'A':actor('one'),'B':actor('two')},clock_unit='days')
        v0=j.player_view('one')
        apply(j,'incident',[{'op':'fact','key':'F1','text':'Una donna è caduta','audience':['*']},{'op':'thread','key':'T1','value':{'text':'Familiari da valutare','audience':[],'certainty':'CANDIDATE','status':'DORMANT','trigger':'identificazione dei responsabili','due':7}}])
        self.assertNotIn('T1',json.dumps(j.player_view('one')));self.assertEqual(j.player_view('one')['pc_known'],{'A':[]})
        apply(j,'learn',[{'op':'knowledge','actor':'A','fact':'F1','known':True}]);apply(j,'week',[{'op':'clock','value':7}]);self.assertEqual(j.due(authorized=True)['threads'],['T1']);self.assertNotIn('T1',j.player_view('one')['threads'])
        j=unpack(pack(j.snapshot(),authorized=True),authorized=True)
        apply(j,'discard',[{'op':'thread','key':'T1','value':{'text':'Familiari da valutare','audience':[],'certainty':'CANDIDATE','status':'DISCARDED','trigger':None,'due':None}}]);self.assertEqual(j.due(authorized=True)['threads'],[]);self.assertIn('F1',j.player_view('one')['facts']);self.assertNotIn('T1',j.player_view('two')['threads'])
        self.assertEqual(j.player_view('two')['pc_known'],{'B':[]})
    def test_long_campaign_replay_and_secret_isolation(self):
        # 100 actors, 100 dormant secret hypotheses, 600 transactions, periodic restore.
        actors={f'A{i}':actor(f'owner{i}') for i in range(100)};j=Journal('long','original',actors,clock_unit='minutes')
        v=j.player_view('owner0');rng=random.Random(274)
        for i in range(100):apply(j,f'thread{i}',[{'op':'thread','key':f'T{i}','value':{'text':'Ipotesi riservata','audience':[],'certainty':'CANDIDATE','status':'DORMANT','trigger':'circostanza futura','due':10000+i}}])
        self.assertEqual(v,j.player_view('owner0'));expected={a:10 for a in actors}
        for n in range(600):
            a=f'A{rng.randrange(1,100)}';d=-1 if expected[a]>5 else 1;e=event(j,f'e{n}',[{'op':'resource','actor':a,'key':'hp','delta':d}]);j.commit(e,authorized=True);expected[a]+=d
            self.assertTrue(j.commit(e,authorized=True)['duplicate'])
            if n%100==99:j=unpack(pack(j.snapshot(),authorized=True),authorized=True)
        self.assertEqual(j.revision,700);self.assertEqual(v,j.player_view('owner0'))
        for a,val in expected.items():self.assertEqual(j.player_view('owner'+a[1:])['actors'][a]['resources']['hp']['value'],val)
        self.assertEqual(audit(j.snapshot(),authorized=True)['counts']['threads'],100)
    def test_chase_provenance_no_double_application(self):
        # Supplied, independently adjudicated outcomes; not a RAW chase resolver.
        j=Journal('chase','dnd_2024',{'A':{'owner':'one','label':'A','resources':{'exhaustion':{'value':2,'max':6},'chase_exhaustion':{'value':0,'max':6}}}},clock_unit='rounds')
        e=event(j,'chase_gain',[{'op':'resource','actor':'A','key':'exhaustion','delta':3},{'op':'resource','actor':'A','key':'chase_exhaustion','delta':3},{'op':'clock','value':3}]);j.commit(e,authorized=True);j=Journal.restore(j.snapshot(),expected_system='dnd_2024');self.assertTrue(j.commit(e,authorized=True)['duplicate'])
        e2=event(j,'rest',[{'op':'resource','actor':'A','key':'exhaustion','delta':-3},{'op':'resource','actor':'A','key':'chase_exhaustion','delta':-3}]);j.commit(e2,authorized=True);j=Journal.restore(j.snapshot());self.assertTrue(j.commit(e2,authorized=True)['duplicate']);r=j.player_view('one')['actors']['A']['resources'];self.assertEqual((r['exhaustion']['value'],r['chase_exhaustion']['value']),(2,0))
        with self.assertRaises(ValueError):Journal.restore(j.snapshot(),expected_system='dnd_2014')
    def test_failed_multi_domain_state_and_roll_retry(self):
        j=Journal('multiplayer','original',{'A':actor('one'),'B':actor('two')});before=j.snapshot()
        bad=event(j,'bad',[{'op':'resource','actor':'A','key':'hp','delta':-1},{'op':'resource','actor':'B','key':'hp','delta':-99}]);
        with self.assertRaises(ValueError):j.commit(bad,authorized=True)
        self.assertEqual(j.snapshot(),before)
        args=dict(event_id='rollEvent',roll_id='R1',actor='A',sides=20,count=1,source='PLAYER_REPORTED',audience=['one'],base=0,results=[14],consent=True,authorized=True)
        j.record_roll(**args);j=Journal.restore(j.snapshot());self.assertTrue(j.record_roll(**args)['duplicate']);self.assertNotIn('R1',json.dumps(j.player_view('two')))
        with self.assertRaises(ValueError):j.record_roll(**{**args,'results':[15]})
if __name__=='__main__':unittest.main()

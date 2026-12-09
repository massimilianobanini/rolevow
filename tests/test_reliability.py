import copy, itertools, json, sys, unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'modules/integrita'))
sys.path.insert(0,str(ROOT/'design-lab/TOOLS'))
from engine import Journal,digest
from math_lab import analyze,compose_pool,dice,Invalid

class State2(unittest.TestCase):
    def init(self):
        return Journal('c','dnd_2024',{'A':{'owner':'one','label':'A','resources':{'hp':{'value':8,'max':10}}},'B':{'owner':'two','label':'B','resources':{}}}, revision_lock='a'*40,clock_unit='minutes')
    def event(self,j,ops,eid='e',kind='adjudication',base=None):
        return {'id':eid,'base':j.revision if base is None else base,'kind':kind,'actor':None,'owner':None,'reason':'verified','changes':ops}
    def apply(self,j,ops,eid='e',kind='adjudication'):return j.commit(self.event(j,ops,eid,kind),authorized=True)
    def thread(self,**kw):return {'text':'known fact','audience':['one'],'certainty':'CANON','status':'ACTIVE','trigger':'secret clue','due':5,**kw}
    def test_resize_atomic(self):
        j=self.init();self.apply(j,[{'op':'resize','actor':'A','key':'hp','value':12,'max':15}]);self.assertEqual(j.player_view('one')['actors']['A']['resources']['hp'],{'value':12,'max':15});before=j.snapshot()
        with self.assertRaises(ValueError):self.apply(j,[{'op':'resize','actor':'A','key':'hp','value':13,'max':15},{'op':'resize','actor':'A','key':'hp','value':16,'max':15}],'bad')
        self.assertEqual(j.snapshot(),before)
    def test_thread_visibility(self):
        j=self.init();v=j.player_view('two');self.apply(j,[{'op':'thread','key':'T1','value':self.thread()},{'op':'thread','key':'T2','value':self.thread(certainty='CANDIDATE',audience=['*'])}]);self.assertEqual(j.player_view('two'),v);v=j.player_view('one');self.assertEqual(v['threads'],{'T1':{'text':'known fact','status':'ACTIVE'}});self.assertNotIn('secret',json.dumps(v));self.assertNotIn('T2',json.dumps(v))
    def test_canon_no_discard(self):
        j=self.init();self.apply(j,[{'op':'thread','key':'T1','value':self.thread()}]);before=j.snapshot()
        for v in [self.thread(certainty='CANDIDATE'),self.thread(status='DISCARDED'),self.thread(text='changed')]:
            with self.assertRaises(ValueError): self.apply(j,[{'op':'thread','key':'T1','value':v}],'bad')
            self.assertEqual(j.snapshot(),before)
        self.apply(j,[{'op':'thread','key':'T1','value':self.thread(status='RESOLVED')}],'close')
        with self.assertRaises(ValueError): self.apply(j,[{'op':'thread','key':'T1','value':self.thread()}],'bad')
    def test_clock_due_only(self):
        j=self.init();self.apply(j,[{'op':'thread','key':'T1','value':self.thread()},{'op':'condition','key':'C1','value':{'actor':'A','label':'slowed','expires':4,'active':True,'audience':['one']}}]);self.assertEqual(j.due(authorized=True),{'threads':[],'conditions':[]});self.apply(j,[{'op':'clock','value':5}],'tick');self.assertEqual(j.due(authorized=True),{'threads':['T1'],'conditions':['C1']});self.assertIn('C1',j.player_view('one')['conditions']);self.assertNotIn('C1',j.player_view('two')['conditions']);self.assertEqual(j.player_view('one')['threads']['T1']['status'],'ACTIVE')
        with self.assertRaises(ValueError):self.apply(j,[{'op':'clock','value':1}],'back')
        with self.assertRaises(ValueError):j.due()
    def test_rng_retry_restore(self):
        j=self.init();kw=dict(event_id='E1',roll_id='R1',actor='A',sides=20,count=2,source='OS_RANDOM',audience=['one'],base=0,consent=True,authorized=True)
        with patch('engine.secrets.randbelow',side_effect=[0,19]) as rng:
            r=j.record_roll(**kw);self.assertEqual(r['roll']['results'],[1,20]);self.assertEqual(rng.call_count,2);self.assertTrue(j.record_roll(**kw)['duplicate']);self.assertEqual(rng.call_count,2);k=Journal.restore(j.snapshot());self.assertEqual(k.record_roll(**kw)['roll'],r['roll']);self.assertEqual(rng.call_count,2)
            with self.assertRaises(ValueError):k.record_roll(**{**kw,'sides':6})
            self.assertEqual(rng.call_count,2)
        self.assertEqual(j.player_view('two')['rolls'],{});self.assertIn('R1',j.player_view('one')['rolls'])
    def test_consent_and_stale_no_draw(self):
        j=self.init();kw=dict(event_id='E1',roll_id='R1',actor='A',sides=20,count=1,source='OS_RANDOM',audience=['one'],base=0,consent=True,authorized=True)
        with patch('engine.secrets.randbelow') as rng:
            for change in ({'consent':False},{'authorized':False},{'base':1},{'results':[1]},{'sides':True},{'audience':['bad']}):
                with self.assertRaises(ValueError):j.record_roll(**{**kw,**change})
            rng.assert_not_called()
        self.assertEqual(j.revision,0)
    def test_player_input(self):
        j=self.init();kw=dict(event_id='E1',roll_id='R1',actor='A',sides=6,count=1,source='PLAYER_REPORTED',audience=['one'],base=0,results=[6],consent=True,authorized=True)
        with patch('engine.secrets.randbelow') as rng:
            self.assertEqual(j.record_roll(**kw)['roll']['results'],[6]);self.assertTrue(j.record_roll(**kw)['duplicate']);rng.assert_not_called()
        with self.assertRaises(ValueError):j.record_roll(**{**kw,'results':[5]})
    def test_legacy_migration(self):
        j=self.init();s=j.snapshot()['data'];s['schema']=1
        for key in ('revision_lock','clock','clock_unit','threads','conditions','rolls','knowledge'):s['initial'].pop(key)
        k=Journal.restore({'data':s,'checksum':digest(s)});self.assertEqual(k.snapshot()['data']['schema'],2);self.assertEqual(k.player_view('one')['actors'],j.player_view('one')['actors'])
        s['events']=[self.event(j,[{'op':'clock','value':5}])]
        with self.assertRaises(ValueError):Journal.restore({'data':s,'checksum':digest(s)})
    def test_hidden_condition_and_cow_rollback(self):
        j=self.init();before=j.player_view('one');self.apply(j,[{'op':'condition','key':'C1','value':{'actor':'A','label':'hidden curse','expires':4,'active':True,'audience':[]}}]);self.assertEqual(j.player_view('one'),before)
        before=j.snapshot()
        ops=[{'op':'resize','actor':'A','key':'hp','value':12,'max':15},{'op':'thread','key':'T1','value':self.thread()},{'op':'resize','actor':'A','key':'hp','value':99,'max':15}]
        with self.assertRaises(ValueError):self.apply(j,ops,'bad')
        self.assertEqual(j.snapshot(),before)
    def test_knowledge_is_not_visibility(self):
        j=self.init();self.apply(j,[{'op':'fact','key':'F1','text':'OOC public clue','audience':['*']},{'op':'fact','key':'F2','text':'private clue','audience':['one']}]);self.assertEqual(j.player_view('one')['pc_known'],{'A':[]});self.assertEqual(j.player_view('two')['pc_known'],{'B':[]});
        self.apply(j,[{'op':'knowledge','actor':'A','fact':'F1','known':True}],'learn');self.assertEqual(j.player_view('one')['pc_known'],{'A':['F1']});self.assertEqual(j.player_view('two')['pc_known'],{'B':[]})
        with self.assertRaises(ValueError):self.apply(j,[{'op':'knowledge','actor':'B','fact':'F2','known':True}],'bad')
        with self.assertRaises(ValueError):self.apply(j,[{'op':'knowledge','actor':'A','fact':'F1','known':False}],'bad2')
        self.assertEqual(Journal.restore(j.snapshot()).snapshot(),j.snapshot())
    def test_clock_without_unit(self):
        j=Journal('c','s',{'A':{'owner':'one','label':'A','resources':{}}})
        with self.assertRaises(ValueError):self.apply(j,[{'op':'clock','value':1}])
        with self.assertRaises(ValueError):self.apply(j,[{'op':'thread','key':'T1','value':self.thread()}])
    def test_roll_injection_and_lock(self):
        j=self.init();r={'actor':'A','sides':20,'results':[20],'source':'OS_RANDOM','audience':['one']}
        with self.assertRaises(ValueError):self.apply(j,[{'op':'roll','key':'R1','value':r}])
        self.assertEqual(j.revision,0)
        for kwargs in ({'expected_system':'dnd_2014'},{'expected_revision_lock':'b'*40}):
            with self.assertRaises(ValueError):Journal.restore(j.snapshot(),**kwargs)
        self.assertEqual(Journal.restore(j.snapshot(),expected_system='dnd_2024',expected_revision_lock='a'*40).snapshot(),j.snapshot())
    def test_real_rng_range(self):
        j=self.init();r=j.record_roll(event_id='E1',roll_id='R1',actor='A',sides=6,count=100,source='OS_RANDOM',audience=['one'],base=0,consent=True,authorized=True)
        self.assertEqual(len(r['roll']['results']),100);self.assertTrue(all(1<=n<=6 for n in r['roll']['results']));self.assertEqual(Journal.restore(j.snapshot()).snapshot(),j.snapshot())
    def test_bounds_and_mutation(self):
        j=self.init();before=j.snapshot();e=self.event(j,[{'op':'thread','key':'T1','value':self.thread()}]);j.commit(e,authorized=True);e['changes'][0]['value']['text']='changed';self.assertEqual(j.player_view('one')['threads']['T1']['text'],'known fact');s=j.snapshot();s['data']['initial']['revision_lock']='bad';
        with self.assertRaises(ValueError):Journal.restore({'data':s['data'],'checksum':digest(s['data'])})
        self.assertNotEqual(before,j.snapshot())

class Math2(unittest.TestCase):
    def test_keep_exhaustive(self):
        for n in range(1,5):
            for k in range(1,n+1):
                for direction in ('high','low'):
                    counter=Counter(sum(sorted(x,reverse=direction=='high')[:k]) for x in itertools.product(range(1,5),repeat=n))
                    actual=compose_pool([{'n':n,'sides':4,'keep':k,'direction':direction}]);self.assertEqual(actual,{x:Fraction(c,4**n) for x,c in counter.items()})
    def test_heterogeneous(self):
        d=compose_pool([{'n':1,'sides':4},{'n':1,'sides':6}],bonus=2);counter=Counter(a+b+2 for a in range(1,5) for b in range(1,7));self.assertEqual(d,{k:Fraction(v,24) for k,v in counter.items()})
    def test_reroll(self):self.assertEqual(compose_pool([{'n':1,'sides':2,'reroll_below':2}]),{1:Fraction(1,4),2:Fraction(3,4)})
    def test_explosion(self):self.assertEqual(compose_pool([{'n':1,'sides':2,'explode_limit':2}]),{1:Fraction(1,2),3:Fraction(1,4),5:Fraction(1,8),6:Fraction(1,8)})
    def test_stats(self):
        r=analyze({'kind':'pool','groups':[{'n':1,'sides':6}],'target':4,'quantiles':['1/2','1']});self.assertEqual(r['mean'],Fraction(7,2));self.assertEqual(r['variance'],Fraction(35,12));self.assertEqual(r['success'],Fraction(1,2));self.assertEqual([x['value'] for x in r['quantiles']],[3,6]);self.assertNotIn('distribution',r)
    def test_mixture(self):
        r=analyze({'kind':'mixture','outcomes':[{'weight':'1/2','constant':0},{'weight':'1/2','groups':[{'n':1,'sides':6}],'bonus':0}],'detail':True});self.assertEqual(r['mean'],Fraction(7,4));self.assertEqual(sum(r['distribution'].values()),1)
    def test_invalid(self):
        for g in ({'n':2,'sides':6,'keep':3},{'n':1,'sides':6,'reroll_below':2,'explode_limit':1},{'n':1,'sides':6,'explode_limit':9},{'n':30,'sides':100,'keep':15}):
            with self.assertRaises(Invalid):compose_pool([g])
        with self.assertRaises(Invalid):analyze({'kind':'mixture','outcomes':[{'weight':'1/2','constant':0}]})
if __name__=='__main__':unittest.main()

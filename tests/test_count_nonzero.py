"""Original abstract fixtures for an arithmetic count, not a ruleset preset."""
import copy,itertools,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from library.sheet_check import check,complete_determined
class CountNonzero(unittest.TestCase):
    def setUp(self):
        self.identity={'system':'abstract','edition':'1'}
        self.kw=dict(expected_system='abstract',expected_edition='1',authorized=True)
        self.sheet=dict(self.identity,values={'a':2,'b':0,'c':1,'d':0,'n':2})
        self.rule=dict(id='count',basis='TABLE_CONFIRMED',ref='original fixture',count_nonzero=['a','b','c','d'],target='n')
        self.contract=dict(self.identity,required=['a','b','c','d','n'],checks=[self.rule])
    def check(self):return check(self.sheet,self.contract,**self.kw)
    def complete(self):return complete_determined(self.sheet,self.contract,**self.kw)
    def test_correct(self):self.assertEqual(self.check()['status'],'CONSISTENT_WITH_INPUT')
    def test_sum_not_count(self):
        self.sheet['values']['n']=3;self.assertEqual(self.check()['status'],'INCONSISTENT')
    def test_forward(self):
        self.sheet['values']['n']=None; before=copy.deepcopy(self.sheet);r=self.complete();self.assertEqual(r['proposed']['n']['value'],2);self.assertEqual(r['status'],'DETERMINED');self.assertEqual(before,self.sheet)
    def test_missing_source(self):
        self.sheet['values']['a']=None;self.sheet['values']['n']=None;self.assertEqual(self.complete()['proposed'],{});self.assertEqual(self.check()['status'],'INCOMPLETE')
    def test_no_reverse(self):
        self.sheet['values']['a']=None;self.assertEqual(self.complete()['proposed'],{})
    def test_duplicate(self):
        self.rule['count_nonzero']=['a','a'];self.assertRaises(ValueError,self.check)
    def test_self_target(self):
        self.rule['count_nonzero'].append('n');self.assertRaises(ValueError,self.check)
    def test_unknown_target(self):
        self.rule['target']='x';self.assertRaises(ValueError,self.check)
    def test_zero(self):
        self.sheet['values']={k:0 for k in self.sheet['values']};self.assertEqual(self.check()['status'],'CONSISTENT_WITH_INPUT')
    def test_exhaustive(self):
        for vals in itertools.product(range(3),repeat=4):
            expected=4-vals.count(0);self.sheet['values']=dict(zip('abcd',vals),n=None);r=self.complete();self.assertEqual(r['proposed']['n']['value'],expected)
            for n in range(5):
                self.sheet['values']['n']=n;self.assertEqual(self.check()['status'],'CONSISTENT_WITH_INPUT' if n==expected else 'INCONSISTENT')
    def test_conflict(self):
        self.sheet['values']['n']=None;self.contract['checks'].append(dict(id='other',basis='TABLE_CONFIRMED',ref='original fixture',field='n',allowed=[3]));self.assertEqual(self.complete()['status'],'CONFLICT')

import copy
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from library.sheet_check import check


class SheetCheck(unittest.TestCase):
    def setUp(self):
        self.identity = {'system': 'fictional-test', 'edition': 'synthetic 1'}
        self.sheet = dict(self.identity, values={'a': 3, 'b': 2, 'total': 5, 'option': 1})
        self.contract = dict(self.identity, required=['a', 'b', 'total', 'option'], checks=[])
        def rule(cid, terms, lo, hi, **kw):
            return dict(id=cid, terms=terms, min=lo, max=hi, basis='TABLE_CONFIRMED', ref='synthetic fixture', **kw)
        self.contract['checks'] = [rule('a-range', {'a':1}, 0, 4), rule('b-range', {'b':1}, 0, 4),
            rule('budget', {'a':1,'b':1}, None, 5), rule('derived', {'total':1,'a':-1,'b':-1},0,0),
            rule('option', {'option':1},0,1), rule('prerequisite', {'a':1},3,None,when={'field':'option','at_least':1})]

    def run_check(self, **kw):
        return check(self.sheet, self.contract, expected_system=kw.pop('system','fictional-test'), expected_edition=kw.pop('edition','synthetic 1'), authorized=kw.pop('authorized',True), **kw)

    def test_valid(self):
        r=self.run_check(); self.assertEqual(r['status'],'CONSISTENT_WITH_INPUT'); self.assertEqual(len(r['checks']),6)
        self.assertIn('no RAW',r['scope'])
    def test_budget_overrun(self):
        self.sheet['values'].update(a=4,total=6)
        self.assertEqual(self.run_check()['status'],'INCONSISTENT')
    def test_derived_error(self):
        self.sheet['values']['total']=4
        self.assertEqual(self.run_check()['status'],'INCONSISTENT')
    def test_prerequisite_failure(self):
        self.sheet['values'].update(a=2,total=4)
        self.assertEqual(self.run_check()['status'],'INCONSISTENT')
    def test_inactive_condition(self):
        self.sheet['values'].update(a=2,total=4,option=0)
        r=self.run_check();self.assertEqual(r['status'],'CONSISTENT_WITH_INPUT');self.assertEqual(r['checks'][-1]['status'],'NOT_APPLICABLE')
    def test_missing_not_zero(self):
        self.sheet['values']['a']=None
        r=self.run_check();self.assertEqual(r['status'],'INCOMPLETE');self.assertEqual(r['missing'],['a'])
    def test_explicit_zero(self):
        self.sheet['values'].update(a=0,total=2,option=0)
        self.assertEqual(self.run_check()['status'],'CONSISTENT_WITH_INPUT')
    def test_missing_condition(self):
        del self.sheet['values']['option']
        self.assertEqual(self.run_check()['status'],'INCOMPLETE')
    def test_unchecked_field(self):
        self.contract['required'].append('extra');self.sheet['values']['extra']=2
        r=self.run_check();self.assertEqual(r['status'],'INCOMPLETE');self.assertEqual(r['unchecked'],['extra'])
    def test_wrong_edition(self):
        with self.assertRaises(ValueError):self.run_check(edition='synthetic 2')
    def test_wrong_system(self):
        with self.assertRaises(ValueError):self.run_check(system='other')
    def test_sheet_identity_mismatch(self):
        self.sheet['edition']='other'
        with self.assertRaises(ValueError):self.run_check()
    def test_consent(self):
        with self.assertRaises(ValueError):self.run_check(authorized=False)
    def test_unknown_basis(self):
        self.contract['checks'][0]['basis']='UNVERIFIED'
        with self.assertRaises(ValueError):self.run_check()
    def test_unknown_field(self):
        self.sheet['values']['surprise']=3
        with self.assertRaises(ValueError):self.run_check()
    def test_reject_bool_float_huge(self):
        for v in (True,2.0,10**10):
            with self.subTest(v=v):
                self.sheet['values']['a']=v
                with self.assertRaises(ValueError):self.run_check()
    def test_no_mutation(self):
        s,c=copy.deepcopy(self.sheet),copy.deepcopy(self.contract)
        self.assertEqual(self.run_check(),self.run_check());self.assertEqual((self.sheet,self.contract),(s,c))
    def test_duplicate_check(self):
        self.contract['checks'].append(copy.deepcopy(self.contract['checks'][0]))
        with self.assertRaises(ValueError):self.run_check()
    def test_empty_checks(self):
        self.contract['checks']=[]
        with self.assertRaises(ValueError):self.run_check()
    def test_invalid_bounds(self):
        self.contract['checks'][0].update(min=5,max=4)
        with self.assertRaises(ValueError):self.run_check()
    def test_invalid_condition(self):
        self.contract['checks'][-1]['when']['field']='missing'
        with self.assertRaises(ValueError):self.run_check()
    def test_incomplete_and_error(self):
        self.sheet['values'].update(a=5,b=None)
        self.assertEqual(self.run_check()['status'],'INCONSISTENT')

    def test_allowed_value(self):
        self.contract['checks'].append(dict(id='allowed',field='a',allowed=[1,3],basis='TABLE_CONFIRMED',ref='fixture'))
        self.assertEqual(self.run_check()['status'],'CONSISTENT_WITH_INPUT')
        self.sheet['values'].update(a=4,total=6)
        self.assertEqual(self.run_check()['checks'][-1]['status'],'FAIL')
    def test_distribution_checks_multiset_not_sum(self):
        self.contract['checks'].append(dict(id='distribution',fields=['a','b'],expected=[2,3],basis='VERIFIED_RULE',ref='synthetic fixture'))
        self.assertEqual(self.run_check()['checks'][-1]['status'],'PASS')
        self.sheet['values'].update(a=4,b=1,total=5)
        self.assertEqual(self.run_check()['checks'][-1]['status'],'FAIL')
    def test_distribution_order_irrelevant(self):
        self.contract['checks'].append(dict(id='distribution',fields=['b','a'],expected=[3,2],basis='AGREED_RULING',ref='fixture'))
        self.assertEqual(self.run_check()['checks'][-1]['status'],'PASS')
    def test_distribution_duplicate_field(self):
        self.contract['checks'].append(dict(id='distribution',fields=['a','a'],expected=[3,3],basis='TABLE_CONFIRMED',ref='fixture'))
        with self.assertRaises(ValueError):self.run_check()
    def test_distribution_wrong_length(self):
        self.contract['checks'].append(dict(id='distribution',fields=['a','b'],expected=[2],basis='TABLE_CONFIRMED',ref='fixture'))
        with self.assertRaises(ValueError):self.run_check()
    def test_allowed_duplicate(self):
        self.contract['checks'].append(dict(id='allowed',field='a',allowed=[3,3],basis='TABLE_CONFIRMED',ref='fixture'))
        with self.assertRaises(ValueError):self.run_check()
    def test_unknown_check_format(self):
        self.contract['checks'].append(dict(id='wrong',field='a',allowed=[3],terms={'a':1},basis='TABLE_CONFIRMED',ref='fixture'))
        with self.assertRaises(ValueError):self.run_check()

if __name__ == '__main__': unittest.main()


class DeterminedCompletion(unittest.TestCase):
    def setUp(self):
        self.identity = {'system': 'fictional-test', 'edition': 'synthetic 1'}
        self.sheet = dict(self.identity, values={'a': 3, 'b': 2, 'total': None})
        self.contract = dict(self.identity, required=['a', 'b', 'total'], checks=[
            self.rule('sum', {'a': 1, 'b': 1, 'total': -1}, 0, 0)])

    def rule(self, cid, terms, lo, hi, **kw):
        return dict(id=cid, terms=terms, min=lo, max=hi, basis='VERIFIED_RULE', ref='synthetic fixture', **kw)

    def run_completion(self, **kw):
        from library.sheet_check import complete_determined
        return complete_determined(self.sheet, self.contract, expected_system=kw.get('system', 'fictional-test'),
                                   expected_edition=kw.get('edition', 'synthetic 1'), authorized=kw.get('authorized', True))

    def test_exact_sum(self):
        r=self.run_completion(); self.assertEqual(r['status'],'DETERMINED');self.assertEqual(r['proposed']['total']['value'],5)
        self.assertEqual(r['proposed']['total']['provenance'][0]['id'],'sum')
    def test_no_mutation(self):
        old=copy.deepcopy((self.sheet,self.contract));self.run_completion();self.assertEqual((self.sheet,self.contract),old)
    def test_no_guess(self):
        self.sheet['values']['a']=None;r=self.run_completion();self.assertEqual(r['status'],'PARTIAL');self.assertEqual(r['proposed'],{})
    def test_chained(self):
        self.contract['required'].append('next');self.contract['checks'].append(self.rule('next',{'total':2,'next':-1},0,0))
        r=self.run_completion();self.assertEqual(r['proposed']['next']['value'],10);self.assertEqual(r['status'],'DETERMINED')
    def test_conflicting(self):
        self.contract['checks'].append(self.rule('other',{'total':1},6,6));r=self.run_completion();self.assertEqual(r['status'],'CONFLICT');self.assertFalse(r['proposed'])
    def test_nonintegral(self):
        self.contract['checks']=[self.rule('half',{'total':2},3,3)];r=self.run_completion();self.assertEqual(r['status'],'CONFLICT')
    def test_conditional_missing(self):
        self.sheet['values']['a']=None;self.contract['checks']=[self.rule('active',{'total':1},5,5,when={'field':'a','at_least':1})];self.assertFalse(self.run_completion()['proposed'])
    def test_singleton(self):
        self.contract['checks'].append(dict(id='fixed',field='total',allowed=[5],basis='TABLE_CONFIRMED',ref='fixture'))
        r=self.run_completion();self.assertEqual(len(r['proposed']['total']['provenance']),2)
    def test_distribution(self):
        self.contract['checks']=[dict(id='distribution',fields=['a','b','total'],expected=[3,2,1],basis='VERIFIED_RULE',ref='fixture')]
        self.assertEqual(self.run_completion()['proposed']['total']['value'],1)
    def test_incompatible_distribution(self):
        self.contract['checks']=[dict(id='distribution',fields=['a','b','total'],expected=[4,2,1],basis='VERIFIED_RULE',ref='fixture')]
        self.assertEqual(self.run_completion()['status'],'CONFLICT')
    def test_nonunique_interval(self):
        self.contract['checks']=[self.rule('interval',{'total':1},1,5)];self.assertFalse(self.run_completion()['proposed'])
    def test_new_value_violates_constraint(self):
        self.contract['checks'].append(self.rule('cap',{'total':1},0,4));r=self.run_completion();self.assertEqual(r['status'],'CONFLICT');self.assertFalse(r['proposed'])
    def test_existing_error(self):
        self.sheet['values']['total']=4;self.assertEqual(self.run_completion()['status'],'CONFLICT')
    def test_identity_and_authorization(self):
        for kw in ({'edition':'other'},{'system':'other'},{'authorized':False}):
            with self.assertRaises(ValueError):self.run_completion(**kw)

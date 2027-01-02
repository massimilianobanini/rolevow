"""Original synthetic fixtures; no imported character sheets or private data."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from library.sheet_check import review_creation


class CreationReview(unittest.TestCase):
    def setUp(self):
        self.identity = {'system': 'fictional-test', 'edition': 'synthetic 1'}
        self.basis = {'basis': 'TABLE_CONFIRMED', 'ref': 'synthetic fixture'}
        self.sheet = dict(self.identity, values={'a': 3, 'b': 2})
        self.contract = dict(self.identity, required=['a', 'b'], checks=[dict(self.basis, id='budget', terms={'a': 1, 'b': 1}, min=5, max=5)])
        self.req = dict(self.identity, profile='standard', text_fields=[dict(self.basis, id='name'), dict(self.basis, id='goal')], numeric_scope=dict(self.basis, kind='REQUIRED'), unresolved=[])
        self.details = {'name': 'Neri', 'goal': 'Find a missing letter'}

    def review(self, **kw):
        return review_creation(self.sheet, self.contract, self.req, self.details,
                               expected_system=kw.get('system', 'fictional-test'),
                               expected_edition=kw.get('edition', 'synthetic 1'),
                               expected_profile=kw.get('profile', 'standard'), authorized=kw.get('authorized', True))

    def test_ready_scoped(self):
        r=self.review(); self.assertEqual(r['status'], 'READY_WITHIN_INPUT'); self.assertIn('no RAW', r['scope'])
    def test_missing_narrative(self):
        del self.details['goal']; r=self.review(); self.assertEqual(r['status'], 'INCOMPLETE'); self.assertEqual(r['missing_text'], ['goal'])
    def test_missing_numeric(self):
        self.sheet['values']['a']=None; r=self.review(); self.assertEqual(r['status'], 'INCOMPLETE'); self.assertEqual(r['numeric_review']['missing'], ['a'])
    def test_inconsistent_numeric_with_missing_text(self):
        self.sheet['values']['a']=5; del self.details['name']; self.assertEqual(self.review()['status'], 'INCONSISTENT')
    def test_unresolved_requirement(self):
        self.req['unresolved']=['special feature not yet verified']; r=self.review(); self.assertEqual(r['status'], 'INCOMPLETE'); self.assertEqual(r['unresolved'], self.req['unresolved'])
    def test_unknown_profile(self):
        with self.assertRaises(ValueError): self.review(profile='other')
    def test_wrong_edition(self):
        with self.assertRaises(ValueError): self.review(edition='other')
    def test_wrong_system(self):
        with self.assertRaises(ValueError): self.review(system='other')
    def test_no_authority(self):
        with self.assertRaises(ValueError): self.review(authorized=False)
    def test_unknown_field(self):
        self.details['unused']='x'
        with self.assertRaises(ValueError): self.review()
    def test_empty_text(self):
        self.details['name']='   '
        with self.assertRaises(ValueError): self.review()
    def test_unverified_requirement(self):
        self.req['text_fields'][0]['basis']='UNVERIFIED'
        with self.assertRaises(ValueError): self.review()
    def test_duplicate_field(self):
        self.req['text_fields'].append(self.req['text_fields'][0])
        with self.assertRaises(ValueError): self.review()
    def test_narrative_only(self):
        self.sheet=self.contract=None; self.req['numeric_scope']['kind']='NOT_APPLICABLE'; r=self.review(); self.assertEqual(r['status'],'READY_WITHIN_INPUT');self.assertIsNone(r['numeric_review'])
    def test_no_bypass_numeric_scope(self):
        self.req['numeric_scope']['kind']='NOT_APPLICABLE'
        with self.assertRaises(ValueError): self.review()
    def test_no_empty_contract(self):
        self.sheet=self.contract=None;self.req['numeric_scope']['kind']='NOT_APPLICABLE';self.req['text_fields']=[];self.details={}
        with self.assertRaises(ValueError):self.review()
    def test_no_mutation(self):
        before=copy.deepcopy((self.sheet,self.contract,self.req,self.details)); self.review(); self.assertEqual((self.sheet,self.contract,self.req,self.details),before)
    def test_numeric_unchecked_field(self):
        self.contract['required'].append('extra'); self.sheet['values']['extra']=0; self.assertEqual(self.review()['status'],'INCOMPLETE')


if __name__ == '__main__': unittest.main()

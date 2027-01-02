"""Synthetic material tests; not validation of a proprietary game procedure."""
import copy
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from modules.integrita.random_draw import draw, probability_at_least

class AssistedMaterial(unittest.TestCase):
    def test_traditional_cards_exhaustive_draw(self):
        deck=[f'{s}-{r}' for s in ('cups','coins','swords','clubs') for r in range(1,11)]
        state={'pool':deck,'events':{}};selected=[]
        for i in range(40):
            r=draw(state,f'card-{i}',1,authorized=True,consent=True)
            self.assertEqual(len(state['pool'])-len(r['state']['pool']),1)
            selected.extend(r['record']['selected']);state=r['state']
        self.assertCountEqual(selected,deck);self.assertEqual(state['pool'],[])
        with self.assertRaises(ValueError):draw(state,'card-40',1,authorized=True,consent=True)
    def test_traditional_tombola_exhaustive_draw(self):
        pool=[str(i) for i in range(1,91)];state={'pool':pool,'events':{}};out=[]
        for i in range(90):
            r=draw(state,f'ball-{i}',1,authorized=True,consent=True);state=r['state'];out.extend(r['record']['selected'])
        self.assertCountEqual(out,pool);self.assertEqual(len(state['events']),90)
    def test_retry_uses_receipt_without_rng(self):
        state={'pool':['a','b','c'],'events':{}};r=draw(state,'id-1',1,authorized=True,consent=True)
        with patch('modules.integrita.random_draw.secrets.randbelow',side_effect=AssertionError('unexpected RNG')):
            again=draw(r['state'],'id-1',1,authorized=True,consent=True)
        self.assertTrue(again['duplicate']);self.assertEqual(again['record'],r['record']);self.assertEqual(again['state'],r['state'])
    def test_no_consent_or_wrong_count(self):
        state={'pool':['a'],'events':{}};before=copy.deepcopy(state)
        for kw in ({'authorized':True,'consent':False},{'authorized':False,'consent':True}):
            with self.assertRaises(ValueError):draw(state,'id-1',1,**kw)
        with self.assertRaises(ValueError):draw(state,'id-1',2,authorized=True,consent=True)
        self.assertEqual(state,before)
    def test_exact_generic_probabilities(self):
        self.assertEqual(probability_at_least(40,10,1,1),Fraction(1,4))
        self.assertEqual(probability_at_least(90,1,1,1),Fraction(1,90))
    def test_mode_contracts(self):
        import json
        profiles={p['id']:p for p in json.loads((ROOT/'library/RULES-INDEX.json').read_text())['profiles']}
        self.assertEqual(profiles['green-oaks-2022']['mode'],'INDIPENDENTE_ASSISTITO')
        self.assertEqual(profiles['vampiri-v5']['mode'],'INDIPENDENTE_ASSISTITO')
        self.assertEqual(profiles['swade']['mode'],'SCELTA_ALTERNATIVA')
        for k in ('green-oaks-2022','vampiri-v5','swade'):self.assertEqual(profiles[k]['quickstart']['mode'],'assist')

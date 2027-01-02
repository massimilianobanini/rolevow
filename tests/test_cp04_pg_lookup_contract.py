"""Static and synthetic CP04 checks; no generalist or independent play claim."""
import json,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from library.sheet_check import check,complete_determined
from library.rules_lookup import lookup

def read(name):return (ROOT/name).read_text(encoding='utf-8')
class P0Contract(unittest.TestCase):
 def test_unknown_core(self):
  for x in ('Unknown System Discovery','missing dedicated adapter is not a prohibition','autonomously consult','including nonnumeric','before the first dependent roll','Missing is not zero','never interpret creation delegation as dice consent'):
   self.assertIn(x,read('core/CORE.md'))
 def test_fallbacks(self):
  for path,terms in [('BOOTSTRAP.md',['post-gate CORE discovers lawful rules']),('START-HERE.md',['even without a dedicated adapter','autonomously retrieve','before the first dependent risk']),('player/PLAYER.md',['numeric and nonnumeric requirements','before the first dependent roll','discover lawful sources']),('protocols/PROTOCOLS.md',['independently retrieve and verify lawfully usable rules'])]:
   for term in terms:self.assertIn(term,read(path),path)
 def test_assisted_no_redundant_confirmation(self):
  for p in ROOT.glob('adapters/*/QUICKSTART.md'):
   self.assertNotIn('The table confirms the rule and actual outcomes within the permitted scope.',p.read_text(),str(p))
  self.assertIn('targeted lawful lookup',read('library/INDEPENDENT-ASSISTANCE.md'))
 def test_no_preload(self):
  m=json.loads(read('library/RUNTIME-MANIFEST.json'));self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md']);self.assertLessEqual(len((ROOT/'BOOTSTRAP.md').read_bytes()),24147)
 def test_unknown_no_forced_route_and_numeric_review(self):
  with self.assertRaises(ValueError):lookup('synthetic-unregistered-test')
  ident={'system':'synthetic-unregistered-test','edition':'test-1'};sheet={**ident,'values':{'a':2,'b':None}}
  contract={**ident,'required':['a','b'],'checks':[{'id':'sum','basis':'TABLE_CONFIRMED','ref':'synthetic fixture','terms':{'a':1,'b':1},'min':5,'max':5}]}
  r=complete_determined(sheet,contract,expected_system=ident['system'],expected_edition=ident['edition'],authorized=True)
  self.assertEqual(r['proposed']['b']['value'],3);self.assertIsNone(sheet['values']['b']);self.assertEqual(check({**ident,'values':{'a':2,'b':3}},contract,expected_system=ident['system'],expected_edition=ident['edition'],authorized=True)['status'],'CONSISTENT_WITH_INPUT')
 def test_specific_restrictions(self):
  self.assertIn('Do not insert, request, upload, summarize, process or reconstruct content from Pinnacle publications',read('adapters/swade/ADAPTER.md'));self.assertIn('A third party\'s authorization is not RoleVow\'s authorization',read('adapters/swade/SOURCES.md'));self.assertIn('not specific permission for conversational AI',read('adapters/cyberpunk-red/NOTICE.md'))
 def test_no_claim_of_empirical_validation(self):
  self.assertIn('general AI output is not evidence',read('AFFIDABILITA-E-MIGLIORAMENTO.md'));self.assertIn('not external network access',read('library/RULES-LOOKUP.md'))

"""P0 contract regression; no claim of actual LLM or legal validation."""
import unittest,json,copy
from pathlib import Path
from library.sheet_check import review_creation, complete_determined
ROOT=Path(__file__).resolve().parents[1]
def read(p):return (ROOT/p).read_text(encoding='utf-8')
class FinalPGReadiness(unittest.TestCase):
 def test_no_adapter_ceiling(self):
  core=read('core/CORE.md'); self.assertIn('whether or not a profile exists',core);self.assertIn('not just a minimal playable projection',core);self.assertIn('not a completeness ceiling',core);self.assertIn('conventional support estimate is not by itself a reason to stop',core)
 def test_player_precedence(self):
  p=read('player/PLAYER.md');self.assertIn('advance the requested play or delegated character creation without a new menu',p);self.assertIn('all applicable verified ruleset fields and prerequisites',p);self.assertIn('other systems use their own verified starting procedures',p)
 def test_lookup_known_and_unknown(self):
  p=read('library/RULES-LOOKUP.md');self.assertIn('A local NOT_FOUND or an unavailable adapter is not proof',p);self.assertIn('actual permitted web retrieval',p);self.assertIn('official coverage is incomplete',p);self.assertIn('distinguish actual accessed rules from snippets',p)
 def test_generation_roll_vs_gameplay(self):
  for p in ('core/CORE.md','START-HERE.md'):
   s=read(p);self.assertIn('character-generation rolls',s);self.assertIn('consent',s);self.assertIn('dependent gameplay',s)
 def test_assisted_not_autonomous(self):
  s=read('adapters/cyberpunk-red/QUICKSTART.md');self.assertIn('do not require a supplied sheet when the necessary permitted verified inputs suffice',s);self.assertIn('within the local NOTICE',s);self.assertIn('not autonomous play',s)
 def test_semantics_not_presence(self):
  self.assertIn('Review semantic eligibility separately',read('core/CORE.md'));self.assertIn('cannot certify semantic eligibility',read('library/RULES-LOOKUP.md'))
 def test_fallback_without_code(self):
  self.assertIn('if code execution is unavailable, perform and check the arithmetic directly',read('core/CORE.md'));self.assertIn('no-web or blocked facts remain labelled pending',read('START-HERE.md'))
 def test_pre_gate_and_no_new_routes(self):
  m=json.loads(read('library/RUNTIME-MANIFEST.json')); self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md']);self.assertEqual(len(json.loads(read('library/RULES-INDEX.json'))['profiles']),77)
 def test_synthetic_non_numeric_and_missing_eligibility(self):
  ids={'system':'unregistered-fixture','edition':'1','profile':'creation'}; req={**ids,'text_fields':[{'id':'identity','basis':'TABLE_CONFIRMED','ref':'fixture'}],'numeric_scope':{'kind':'NOT_APPLICABLE','basis':'TABLE_CONFIRMED','ref':'fixture'},'unresolved':['eligibility not verified']};args={'expected_system':ids['system'],'expected_edition':ids['edition'],'expected_profile':ids['profile'],'authorized':True};before=copy.deepcopy(req)
  self.assertEqual(review_creation(None,None,req,{'identity':'example'},**args)['status'],'INCOMPLETE');self.assertEqual(req,before);self.assertEqual(review_creation(None,None,dict(req,unresolved=[]),{'identity':'example'},**args)['status'],'READY_WITHIN_INPUT')
 def test_synthetic_multi_stage_deductions(self):
  ids={'system':'unregistered-fixture','edition':'1'};sheet={**ids,'values':{'a':2,'b':None,'c':None}};c={**ids,'required':['a','b','c'],'checks':[{'id':'a','basis':'TABLE_CONFIRMED','ref':'fixture','field':'a','allowed':[2]},{'id':'ab','basis':'TABLE_CONFIRMED','ref':'fixture','terms':{'a':1,'b':1},'min':5,'max':5},{'id':'bc','basis':'TABLE_CONFIRMED','ref':'fixture','terms':{'b':2,'c':-1},'min':0,'max':0}]};before=copy.deepcopy(sheet);result=complete_determined(sheet,c,expected_system=ids['system'],expected_edition=ids['edition'],authorized=True);self.assertEqual(result['status'],'DETERMINED');self.assertEqual(result['proposed']['c']['value'],6);self.assertEqual(sheet,before)

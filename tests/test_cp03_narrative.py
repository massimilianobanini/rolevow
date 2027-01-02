"""CP03 static contract regression: no LLM, human, canon or licence certification."""
import hashlib,json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return (ROOT/p).read_text(encoding='utf-8')
SLUGS='fantasy-eroico horror-gotico sopravvivenza-arida guerra-epica multiverso sandbox-sotterraneo fantasy-corale navigazione-cosmica governo-successioni mitologia-eroica politica-urbana accademia-magica esplorazione-culturale fantasy-tecnologico'.split()
class NarrativeCP03(unittest.TestCase):
 def test_profile_inventory(self):
  self.assertEqual(set(p.stem for p in (ROOT/'library/settings/genres').glob('*.md')),set(SLUGS))
  links=re.findall(r'\(settings/genres/([a-z-]+)\.md\)',read('library/SETTING-ASSISTANCE.md'))
  self.assertCountEqual(links,SLUGS)
 def test_profile_contracts(self):
  for slug in SLUGS:
   with self.subTest(slug=slug):
    s=read(f'library/settings/genres/{slug}.md')
    for t in ('Post-gate only','preserve confirmed system, edition and state','No implicit modifier','no parallel ledger','No quota','Do not advance state','not canon','no extra reads','../../SETTING-ASSISTANCE.md','CC BY 4.0','5e6f20e6f9c0dd43920753c89060973e3df1f5e6'):
     self.assertIn(t,s)
    self.assertNotRegex(s,r'!\[|<iframe|<img|sandbox:/|drive.google.com')
 def test_repertoire_sections_unique(self):
  titles=['## Advanced repertoire','### Cultural References','### Material culture','### Society, institutions','### Multi-sensory direction','### Alternative scenes','### Anti-cliché']
  examples=[];scenes=[]
  for slug in SLUGS:
   s=read(f'library/settings/genres/{slug}.md')
   for title in titles:self.assertEqual(s.count(title),1)
   examples.append(re.search(r'^## Original example: (.+)$',s,re.M)[1]);scenes.append(s.split('### Alternative scenes and consequences\n')[1].split('### Anti-cliché')[0])
  self.assertEqual(len(set(examples)),14);self.assertEqual(len(set(scenes)),14)
 def test_core_single_authority(self):
  s=read('core/CORE.md');self.assertEqual(s.count('**MULTI-SENSORY REINFORCEMENT.**'),1)
  t=s.split('**MULTI-SENSORY REINFORCEMENT.**')[1].split('\n\n')[0]
  for token in ('sight, hearing, smell, touch, taste','temperature, balance, motion, proprioception','pain or fatigue when established','No quota','PC_KNOWN','Separate perception, interpretation and knowledge','never reveal secret causes or bypass required checks','never impose emotions','single authoritative state','No additional read','proposals until confirmed'):
   self.assertIn(token,t)
  self.assertIn('Post-gate, Player and substantive Master work',s)
 def test_comedy(self):
  s=read('core/CORE.md');self.assertEqual(s.count('**COMEDY DIRECTION —'),1)
  t=s.split('**COMEDY DIRECTION —')[1].split('\n\n')[0]
  for token in ('Post-gate only','tone and preferences','earplugs','nodding is not consent','never backdate','Never finish a PC','No required gag','no comedy ledger','FAST LIVE retains existing budget'):
   self.assertIn(token,t)
  s=read('library/MASTER-CRAFT-TOOLBOX.md')
  for token in ('Interrupted speech and reinterpretation','Perceptual misunderstanding and delayed reveal','Callback and consequences','independent source','disability does not imply incompetence'):
   self.assertIn(token,s)
 def test_alias_ingress(self):
  b=read('BOOTSTRAP.md');s=read('START-HERE.md');line=next(l for l in b.splitlines() if l.startswith('**Setting alias:**'))
  self.assertEqual(b.count('**Setting alias:**'),1);self.assertEqual(s.count(line),1)
  self.assertLess(b.index(line),b.index('## STEP 1'))
  for token in ('“Forgotten Realms” = “Reami Dimenticati”','ignore case and extra spaces','EN: Forgotten Realms','IT: Reami Dimenticati (Forgotten Realms) at first mention','preserve system, edition, campaign and state','Never substitute'):
   self.assertIn(token,line)
 def test_selective_routing(self):
  s=read('library/SETTING-ASSISTANCE.md')
  for token in ('zero new reads','open one pertinent profile','Do not reread each turn','never presume memory or cache','never load the entire repertoire','without pretending consultation','necessary lawful rules lookup remains independent','Core is the single narrative authority','Commercial setting requests do not authorize replacement'):
   self.assertIn(token,s)
  c=read('core/CORE.md');self.assertIn('do not also load [Original Genre Play]',c);self.assertIn('Never load all profiles',c)
 def test_no_preload(self):
  m=json.loads(read('library/RUNTIME-MANIFEST.json'));self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md'])
  for p in m['pre_gate']+m['fast_live_narrative']+m['post_gate_order']+list(m['sha256']):self.assertNotIn('settings/genres/',p)
  self.assertEqual(len(json.loads(read('library/RULES-INDEX.json'))['profiles']),77)
 def test_fallback_alignment(self):
  for path,parts in {'player/PLAYER.md':['different sensory abilities','without bypassing a required check','No forced description or joke'],'master/MASTER.md':['indicative, not minimums','direct question needs no atmosphere','authorized recipients'],'START-HERE.md':['post-gate only if CORE is inaccessible','without quotas','apparent assent is not consent'],'fast-master/QUICK.md':['Flash stays within 30 words','no minimum and no extra reads'],'BOOTSTRAP.md':['one or two relevant sensory cues','no extra reading or word-budget change']}.items():
   for part in parts:self.assertIn(part,read(path))
 def test_existing_setting_links(self):
  s=read('library/SETTING-ASSISTANCE.md')
  for p in ('settings/EBERRON.md','settings/JOURNEY-TO-RAGNAROK.md','../adapters/brancalonia-5e2014/ADAPTER.md'):
   self.assertIn(p,s);self.assertTrue((ROOT/'library'/p).resolve().is_file())
 def test_no_efficacy_claim(self):
  s=read('KNOWN-LIMITATIONS.md');self.assertIn('not demonstrated independent conversational behavior',s);self.assertIn('no improvement in fun, canon fidelity or LLM latency',s)
if __name__=='__main__':unittest.main()

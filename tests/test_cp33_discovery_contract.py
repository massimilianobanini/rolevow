"""Static discovery and provenance regression; not conversational evidence."""
import json, re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return (ROOT/p).read_text(encoding='utf-8')
class CP33Discovery(unittest.TestCase):
    def test_bootstrap_scope(self):
        s=read('BOOTSTRAP.md');self.assertIn('77 scoped RPG entry paths',s);self.assertNotIn('33 scoped RPG entry paths',s);self.assertNotIn('All 33 candidate paths',s);self.assertLessEqual(len(s.encode()),24147)
        self.assertIn('available support estimate or NOT EVALUATED',s)
    def test_delegation_post_gate(self):
        s=read('SYSTEM-QUICKSTARTS.md').split('## Delegated system selection — relevance after the gate',1)[1]
        for p in ['Resume, existing PC and explicit system/edition come first','Assistance-only is not autonomous PLAY','conditional is eligible only when its prerequisites are actually satisfied','real agreed random source actually executed','random setting alone never changes the system','No implied consent to PC dice','Family & Mixed Age is an overlay','Mythic is an aid','Do not load all adapters or REFERENCES']:
            self.assertIn(p,s)
        self.assertIn('Explicit system delegation is not omission',read('player/PLAYER.md'))
        self.assertIn('No additional pre-gate reading',read('START-HERE.md').split('### Delegated system choice (post-gate)',1)[1])
    def test_all_new_genres(self):
        idx=json.loads(read('library/RULES-INDEX.json')); profiles=idx['profiles'][33:]; self.assertEqual(len(profiles),44)
        for r in profiles:
            c=read(str(Path(r['path']).with_name('CULTURAL-REFERENCES.md')));genre=re.search(r'Genre: (.*?)\. Do not copy',c)[1]
            for d in ['SYSTEM-QUICKSTARTS.md','QUALE-GDR-SCEGLIERE.md']:
                self.assertIn(f"]({r['quickstart']['path']}) | {genre} | assist |",read(d))
    def test_current_lookup_pin(self):
        idx=json.loads(read('library/RULES-INDEX.json'));s=read('library/RULES-LOOKUP.md');self.assertIn('source_commit '+idx['source_commit'],s);self.assertIn('/blob/'+idx['source_commit']+'/',s)
    def test_core_continuity_and_rights(self):
        s=read('core/CORE.md');self.assertIn('Exactly two REFERENCES triggers',s);self.assertIn('UNVERIFIED_RULE',s);self.assertIn('persistent negative fact',s);self.assertIn('not establish permission',s);self.assertIn('GENRE-CRAFT.md',s)
if __name__=='__main__':unittest.main()

"""CP10 documentary invariants only; not a legal or human-play certification."""
import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding="utf-8")
class CP10Scope(unittest.TestCase):
    def test_expanded_profile_documents(self):
        rows=json.loads(read('library/RULES-INDEX.json'))['profiles'][33:]
        self.assertEqual(len(rows),44)
        for row in rows:
            with self.subTest(profile=row['id']):
                self.assertEqual(row['entry_mode'],'assist')
                base=Path(row['path']).parent
                for name in ('ADAPTER.md','QUICKSTART.md','NOTICE.md','SOURCES.md','REFERENCES.md','CULTURAL-REFERENCES.md'):
                    text=read(base/name)
                    # Bibliographies were localized anew in CP34; other files retain original CP33 attribution.
                    expected = '8ed072ce214519282445ee142dae423632ce8727' if name == 'REFERENCES.md' else '4de7b730b691338e2d68f59a71c93e738847ff2d'
                    self.assertIn(expected,text)
                for name in ('ADAPTER.md','QUICKSTART.md'):
                    text=read(base/name)
                    for token in ('No promise of autonomous GM play','No loading before the gate','Never silently activate another system'):
                        self.assertIn(token,text)
    def test_specific_rights_boundaries(self):
        cases={'pokerole-2e':'franchise creature names','bluebeards-bride':'as AI input or output','spire-core':'without separate established permission','heart-core':'only lawful original facts','dolmenwood':'publisher setting elements','cowboy-bebop-quickstart':'lawful original data','root-rpg':'original locations and factions','star-wars-ffg':'Genesys licence does not extend automatically','ronin':'Do not rely on Third Party License'}
        for ident,token in cases.items():
            with self.subTest(profile=ident):
                for name in ('ADAPTER.md','QUICKSTART.md'):
                    self.assertIn(token,read(f'adapters/{ident}/{name}'))
    def test_daggerheart_provenance(self):
        for p in ('THIRD-PARTY-NOTICES.md','adapters/dh-srd20/ADAPTER.md'):
            text=read(p)
            self.assertNotIn('There are no previous modifications by others.',text)
            self.assertIn('Previous modifications: Divertoscopio',text)
            self.assertIn('No finding that this GitHub/ChatGPT format is authorized',text)
    def test_calculator_licences(self):
        text=read('LICENSE-DOCS.md')
        index=json.loads(read('library/RULES-INDEX.json'))
        items=[p['calculator'] for p in index['profiles'] if 'calculator' in p]+list(index['generic_calculators'].values())
        self.assertEqual(len(items),7)
        for item in items:
            self.assertIn(item['notice'],text)
            self.assertTrue((ROOT/item['notice']).is_file())
        self.assertIn('not merely a file',text)
        self.assertIn('ShareAlike',text)
    def test_mork_scope(self):
        text=read('adapters/mork-borg/NOTICE.md')
        self.assertIn('generative-AI creation',text)
        self.assertIn('no circumvention',text.lower())
    def test_current_no_implicit_validation(self):
        index=json.loads(read('library/RULES-INDEX.json'))
        self.assertTrue(all(x['english_validation']=='NOT_EVALUATED' for x in index['profiles']))
        self.assertIn('not yet a new public commit',read('parity/README.md'))
if __name__=='__main__':unittest.main()

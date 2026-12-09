"""Static checks, not actual-play or permission evidence."""
from pathlib import Path
import unittest
import json

ROOT=Path(__file__).resolve().parents[1]
IDS=["numenera","symbaroum-original","four-against-darkness"]

def read(p):
    return (ROOT/p).read_text(encoding="utf-8")

class ExplorationProfilesTests(unittest.TestCase):
    def test_packages_and_routes(self):
        manifest={e['source']:e for e in json.loads(read('parity/UPSTREAM-MANIFEST.json'))['files']}
        for ident in IDS:
            with self.subTest(profile=ident):
                for file in ('ADAPTER.md','QUICKSTART.md','SOURCES.md','EVIDENZE-FONTI-PUBBLICHE.md','SCENE-DIRECTION.md','CULTURAL-REFERENCES.md'):
                    path=f'adapters/{ident}/{file}'
                    self.assertTrue(read(path).strip())
                    self.assertEqual(manifest[path]['target'],path)
                    self.assertEqual(manifest[path]['status'],'english-staged-review-required')
                quick=f'adapters/{ident}/QUICKSTART.md'
                row=next(l for l in read('SYSTEM-QUICKSTARTS.md').splitlines() if quick in l)
                self.assertTrue(row.endswith('| conditional |'))
                self.assertIn(quick,read('CATALOGO-GDR.md'))
                self.assertIn(f'adapters/{ident}/ADAPTER.md',read('START-HERE.md'))

    def test_resource_and_edition_boundaries(self):
        num=read('adapters/numenera/ADAPTER.md')
        for s in ('Might/Speed/Intellect Pools','three points on the d20 threshold','subtract Edge once','no ordinary roll','17–20','no duplication','technological salvage'):
            self.assertIn(s,num)
        sym=read('adapters/symbaroum-original/ADAPTER.md')
        for s in ('Separate original Symbaroum from Ruins of Symbaroum 5e','never convert to d20 roll-high','no double reduction','Never clear permanent Corruption on rest','opt-in only'):
            self.assertIn(s,sym)
        four=read('adapters/four-against-darkness/ADAPTER.md')
        for s in ('four adventurers','not Expanded 2025','authoritative textual state','do not require PEE','never replacing official tables or probabilities','no imported D&D AC','Previously explored passage does not generate a new room','do not invent XP for every kill'):
            self.assertIn(s,four)

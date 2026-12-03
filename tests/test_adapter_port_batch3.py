"""Static checks, not actual-play or permission evidence."""
from pathlib import Path
import unittest
import json

ROOT=Path(__file__).resolve().parents[1]
IDS=["kids-on-bikes-1e","kids-on-brooms-2020","teens-in-space-2019"]

def read(p):
    return (ROOT/p).read_text(encoding="utf-8")

class PoweredProfilesTests(unittest.TestCase):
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

    def test_edition_resource_and_authority_boundaries(self):
        bikes=read('adapters/kids-on-bikes-1e/ADAPTER.md')
        for s in ('Isolate Deluxe 2018','no Brooms bonuses','owners\' consent','shared authority','not D&D HP'):
            self.assertIn(s,bikes)
        brooms=read('adapters/kids-on-brooms-2020/ADAPTER.md')
        for s in ('Separate ordinary and magical bonuses','no Powered Character imported from Bikes','relevant die + d4','never call it RAW','never reset balances between scenes','no automatic attendance bonus'):
            self.assertIn(s,brooms)
        space=read('adapters/teens-in-space-2019/ADAPTER.md')
        for s in ('do not use Bikes/Brooms currencies','two printed values were corrected','no duplicate purchase or negative resource','The Bind is optional','one reward for Grand Action','without deleting already earned IP'):
            self.assertIn(s,space)

"""Static Dungeonslayers parity checks; not actual play or rights clearance."""
from pathlib import Path
import unittest
import json

ROOT=Path(__file__).resolve().parents[1]
IDS=['dungeonslayers-35','dungeonslayers-4']
def read(p):
    return (ROOT/p).read_text(encoding="utf-8")

class DungeonslayersProfilesTests(unittest.TestCase):
    def test_packages_routes_and_local_notices(self):
        manifest={e['source']:e for e in json.loads(read('parity/UPSTREAM-MANIFEST.json'))['files']}
        for ident in IDS:
            with self.subTest(profile=ident):
                for file in ('ADAPTER.md','QUICKSTART.md','SOURCES.md','LICENSE-NOTICE.md','SCENE-DIRECTION.md','CULTURAL-REFERENCES.md'):
                    path=f'adapters/{ident}/{file}'
                    self.assertTrue(read(path).strip())
                    self.assertEqual(manifest[path]['target'],path)
                    self.assertEqual(manifest[path]['status'],'english-staged-review-required')
                quick=f'adapters/{ident}/QUICKSTART.md'
                row=next(l for l in read('SYSTEM-QUICKSTARTS.md').splitlines() if quick in l)
                self.assertTrue(row.endswith('| play |'))
                self.assertIn(quick,read('CATALOGO-GDR.md'))
                self.assertIn(f'adapters/{ident}/ADAPTER.md',read('START-HERE.md'))
                notice=read(f'adapters/{ident}/LICENSE-NOTICE.md')
                self.assertIn('CC BY-NC-SA 3.0 DE',notice)
                self.assertIn('../../NON-COMMERCIAL-MODULES.md',notice)
                self.assertIn('All textual contributions in this directory',notice)
                self.assertIn(f'adapters/{ident}/LICENSE-NOTICE.md',read('THIRD-PARTY-NOTICES.md'))

    def test_distinct_edition_contracts(self):
        a=read('adapters/dungeonslayers-35/ADAPTER.md')
        for s in ('edition_id: 3.5-en-2009','18 points to BOD/AGI/MIN','HPmax=BOD+TO+10','1+AGI/2','one 20 does not automatically zero all components','Do not apply fourth-edition post-roll allocation','MIN+RE and action cost','Light has zero cooldown','one attempt per lock','no fourth-edition Catching Breath','2 LP and 1 TP','No DS4 Hero Class'):
            self.assertIn(s,a)
        b=read('adapters/dungeonslayers-4/ADAPTER.md')
        for s in ('edition_id: 4-en-2012','BOD/MOB/MND, 20 total points','HPmax=BOD+CO+10','1+MOB/2','first die of 20 cancels entire check','assign dice to blocks after roll','Surprise +10 initiative first round only','MND+IN','critical free switch','Light cooldown 10 rounds','cumulative −2','Catching Breath only with positive HP','2 PP and 1 TP','Hero Class from level 10'):
            self.assertIn(s,b)

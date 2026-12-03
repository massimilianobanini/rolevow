"""Static 7th Sea port checks, not RAW certification or actual play."""
from pathlib import Path
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
BASE='adapters/7th-sea-2e/'
def read(p):
    return (ROOT/p).read_text(encoding="utf-8")

class SeventhSeaPortTests(unittest.TestCase):
    def test_package_and_routes(self):
        manifest={e['source']:e for e in json.loads(read('parity/UPSTREAM-MANIFEST.json'))['files']}
        for f in ('ADAPTER.md','QUICKSTART.md','PROCEDURE.md','SOURCES.md','EVIDENZE-FONTI-PUBBLICHE.md','SCENE-DIRECTION.md','CULTURAL-REFERENCES.md'):
            p=BASE+f
            self.assertTrue(read(p).strip())
            self.assertEqual(manifest[p]['target'],p)
            self.assertEqual(manifest[p]['status'],'english-staged-review-required')
        row=next(l for l in read('SYSTEM-QUICKSTARTS.md').splitlines() if BASE+'QUICKSTART.md' in l)
        self.assertTrue(row.endswith('| conditional |'))
        self.assertIn(BASE+'QUICKSTART.md',read('CATALOGO-GDR.md'))
        self.assertIn(BASE+'ADAPTER.md',read('START-HERE.md'))
        self.assertIn('consult [PROCEDURE.md](PROCEDURE.md) selectively',read(BASE+'ADAPTER.md'))

    def test_extended_mechanical_contract(self):
        p=read(BASE+'PROCEDURE.md')
        for s in ('Skill rank 3','sets totaling 15 for two Raises','rank 5 applies exploding 10s','9,9,2,2 allow two valid sets','8,8,4,1 allow only one valid set','one Hero Point and one Danger Point per die','ordinary tie with Villain favors Villain','increments 1,2,3','fourth critical incapacitates ship','ten additional Skill points','ordinary creation cap rank 3','five Advantage points','three to another Hero','Brutes do not form normal individual Raise pools','Slash','Parry','Riposte','Feint','Bash','Lunge','every fifth wound mark is Dramatic','Fourth ordinarily Helpless','apply agreed reward once','not automatically Corruption'):
            self.assertIn(s,p)
        self.assertIn('No new pool per phrase',p)
        self.assertIn('no reroll',p)

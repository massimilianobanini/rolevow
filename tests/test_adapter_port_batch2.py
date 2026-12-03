"""Static regression checks for the nine newly staged profiles.

These validate file and routing consistency, not live gameplay, RAW accuracy or licence clearance.
"""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROFILES = [
  [
    "call-of-cthulhu-7e",
    "Call of Cthulhu",
    "conditional"
  ],
  [
    "cyberpunk-red",
    "Cyberpunk RED",
    "assist"
  ],
  [
    "draw-steel",
    "Draw Steel",
    "assist"
  ],
  [
    "swade",
    "Savage Worlds",
    "assist"
  ],
  [
    "pasion-de-las-pasiones-quickstart",
    "Pasión de las Pasiones",
    "assist"
  ],
  [
    "fiasco-classic",
    "Fiasco Classic",
    "assist"
  ],
  [
    "tattica-eroica",
    "Heroic Tactics",
    "play"
  ],
  [
    "avventura-pulp-esplosiva",
    "Pulp Adventure with Exploding Dice",
    "play"
  ],
  [
    "passione-e-tradimenti",
    "Passion and Betrayal",
    "play"
  ]
]
ORIGINALS = [
    ('draw-steel','tattica-eroica'),
    ('swade','avventura-pulp-esplosiva'),
    ('pasion-de-las-pasiones-quickstart','passione-e-tradimenti'),
]

def read(path):
    return (ROOT / path).read_text(encoding='utf-8')

class AdapterPortTests(unittest.TestCase):
    def test_complete_packages_and_manifest(self):
        manifest = json.loads(read('parity/UPSTREAM-MANIFEST.json'))
        entries = {item['source']:item for item in manifest['files']}
        n = 0
        for ident, name, mode in PROFILES:
            files = ['ADAPTER.md','QUICKSTART.md','SOURCES.md','SCENE-DIRECTION.md','CULTURAL-REFERENCES.md']
            if mode != 'play':
                files.append('EVIDENZE-FONTI-PUBBLICHE.md')
            for filename in files:
                with self.subTest(profile=ident,file=filename):
                    path = f'adapters/{ident}/{filename}'
                    self.assertTrue(read(path).strip())
                    self.assertEqual(entries[path]['target'],path)
                    self.assertEqual(entries[path]['status'],'english-staged-review-required')
                    n += 1
        self.assertEqual(n,51)

    def test_routes_and_modes(self):
        quick, catalog, support, start = [read(p) for p in ('SYSTEM-QUICKSTARTS.md','CATALOGO-GDR.md','SYSTEM-SUPPORT.md','START-HERE.md')]
        for ident,name,mode in PROFILES:
            with self.subTest(profile=ident):
                link = f'adapters/{ident}/QUICKSTART.md'
                row = next(line for line in quick.splitlines() if link in line)
                self.assertTrue(row.endswith(f'| {mode} |'))
                self.assertIn(link,catalog)
                self.assertIn(f'adapters/{ident}/ADAPTER.md',start)
                self.assertIn(name,support)
                text = read(link)
                self.assertIn('Only after gate',text)
                self.assertIn('delegable fields only',text)
                if mode == 'assist':
                    self.assertIn('not autonomous play',text)
                    self.assertIn('No autonomous-play percentage',text)

    def test_alternatives_explicit_and_separate(self):
        for official,original in ORIGINALS:
            with self.subTest(profile=official):
                a = read(f'adapters/{official}/ADAPTER.md')
                b = read(f'adapters/{original}/ADAPTER.md')
                self.assertIn(f'../{original}/ADAPTER.md',a)
                self.assertIn('Never substitute silently',a)
                self.assertIn('Activate only on explicit selection',b)
                self.assertIn('Original playable contract',b)
        swade = read('adapters/swade/ADAPTER.md')
        self.assertIn('Lawful ownership does not change this limit',swade)
        self.assertIn('without RAW adjudication',swade)
        self.assertIn('Do not assume Creator License or indemnification',read('adapters/draw-steel/ADAPTER.md'))

    def test_original_numeric_contracts(self):
        heroic=read('adapters/tattica-eroica/ADAPTER.md')
        for s in ('6 endurance points','two d10','-2 to +2','11–15','16+','0 momentum','maximum 3','Spend 2','recover 2 endurance'):
            self.assertIn(s,heroic)
        pulp=read('adapters/avventura-pulp-esplosiva/ADAPTER.md')
        for s in ('d6, d8 and d10','Endurance 5','initial drive 2 (maximum 3)','5 ordinary, 8 difficult, 12 exceptional','6, 6, 2 = 14','1 drive for +2','at least 5','1 endurance damage (2 with advantage)'):
            self.assertIn(s,pulp)
        drama=read('adapters/passione-e-tradimenti/ADAPTER.md')
        for s in ('two d6','-1 to +2','Up to 6','7–9','10+','no roll to force relationships'):
            self.assertIn(s,drama)

"""Static edition, routing and attribution checks; not actual play or rights clearance."""
from pathlib import Path
import unittest
import json

ROOT=Path(__file__).resolve().parents[1]
PROFILES=[["lex-arcana","conditional"],["l5r-5e-2018","conditional"],["sine-requie","conditional"],["blades-in-the-dark","play"],["mork-borg","assist"]]
def read(p):
    return (ROOT/p).read_text(encoding="utf-8")

class EditionProfilesTests(unittest.TestCase):
    def test_packages_and_routes(self):
        manifest={e['source']:e for e in json.loads(read('parity/UPSTREAM-MANIFEST.json'))['files']}
        n=0
        for ident,mode in PROFILES:
            with self.subTest(profile=ident):
                entries=[e for p,e in manifest.items() if p.startswith(f'adapters/{ident}/')]
                self.assertIn(len(entries),(6,7))
                for e in entries:
                    self.assertTrue(read(e['target']).strip())
                    self.assertEqual(e['status'],'english-staged-review-required')
                    n+=1
                quick=f'adapters/{ident}/QUICKSTART.md'
                row=next(l for l in read('SYSTEM-QUICKSTARTS.md').splitlines() if quick in l)
                self.assertTrue(row.endswith(f'| {mode} |'))
                self.assertIn(quick,read('CATALOGO-GDR.md'))
                self.assertIn(f'adapters/{ident}/ADAPTER.md',read('START-HERE.md'))
        self.assertEqual(n,31)

    def test_edition_boundaries(self):
        lex=read('adapters/lex-arcana/ADAPTER.md')
        for s in ('success only if exceeding SD','d20 + bonus against DC/AC','do not import Classic thresholds','no silent campaign conversion'):
            self.assertIn(s,lex)
        self.assertIn('cannot delegate',read('adapters/lex-arcana/QUICKSTART.md'))
        l5r=read('adapters/l5r-5e-2018/ADAPTER.md')
        for s in ('Do not import Adventures in Rokugan d20','Player selects kept dice','opportunities and Strife separately','no stance without choice'):
            self.assertIn(s,l5r)
        sine=read('adapters/sine-requie/ADAPTER.md')
        for s in ('Lock Gold 2011','never change after drawing','not d20 bonuses','discard ledger','no regeneration'):
            self.assertIn(s,sine)

    def test_blades_and_borg_rules(self):
        blades=read('adapters/blades-in-the-dark/ADAPTER.md')
        for s in ('controlled/risky/desperate','limited/standard/great','zero dice roll two and keep lower','4–5 outcome with consequence','6 minus highest resistance die','no rewriting established facts'):
            self.assertIn(s,blades)
        borg=read('adapters/mork-borg/ADAPTER.md')
        for s in ('independent assistance','does not distribute game-specific procedures','Do not systematically reconstruct','No implicit substitute system','Retrying does not repeat rolls or costs'):
            self.assertIn(s,borg)
        rules=read('adapters/mork-borg/RULES.md')
        for s in ('does not contain MÖRK BORG rules','does not determine missing thresholds','Do not invent rules or rolls'):
            self.assertIn(s,rules)
        for s in ('d20 + STR/AGI/PRE/TOU >= DR','0/d2/d4/d6','Seventh fixed 7:7'):
            self.assertNotIn(s,rules)

    def test_local_and_public_attributions(self):
        blade='This work is based on Blades in the Dark (found at http://www.bladesinthedark.com/), product of One Seven Design, developed and authored by John Harper, and licensed for our use under the Creative Commons Attribution 3.0 Unported license (http://creativecommons.org/licenses/by/3.0/).'
        borg='RoleVow is an independent production by Massimiliano Banini and is not affiliated with Ockult Örtmästare Games or Stockholm Kartell. It is published under the MÖRK BORG Third Party License.'
        self.assertIn(blade,read('adapters/blades-in-the-dark/LICENSE-NOTICE.md'))
        self.assertIn(blade,read('THIRD-PARTY-NOTICES.md'))
        for p in ('adapters/mork-borg/NOTICE.md','adapters/mork-borg/ADAPTER.md','THIRD-PARTY-NOTICES.md','index.html'):
            self.assertNotIn(borg,read(p))
            self.assertIn('independent assistance',read(p).lower())
        for p in ('adapters/mork-borg/NOTICE.md','THIRD-PARTY-NOTICES.md','index.html'):
            self.assertIn('Ockult Örtmästare Games',read(p))
            self.assertIn('Stockholm Kartell',read(p))
        for p in ('THIRD-PARTY-NOTICES.md','index.html'):
            self.assertIn('MÖRK BORG is copyright Ockult Örtmästare Games and Stockholm Kartell.',read(p))
            self.assertIn('MÖRK BORG is ©2019 Ockult Örtmästare Games and Stockholm Kartell.',read(p))
        self.assertIn('Creative Commons Attribution 3.0 Unported license',read('index.html'))

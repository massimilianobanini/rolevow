"""Local dependency and operational regression checks; not human playtest or legal certification."""
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding="utf-8")
class CandidateDependencies(unittest.TestCase):
    def test_local_document_dependencies(self):
        names=["README.md","BOOTSTRAP.md","START-HERE.md","SYSTEM-QUICKSTARTS.md","THIRD-PARTY-NOTICES.md","core/CORE.md","master/MASTER.md","player/PLAYER.md","protocols/PROTOCOLS.md","protocols/CHASE.md","design-lab/START.md","design-lab/ROUTER.md","design-lab/CORE.md","fast-master/QUICK.md","fast-master/INTEGRATION.md"]
        files=[ROOT/n for n in names]+list((ROOT/"adapters").glob("*/ADAPTER.md"))
        self.assertEqual(len(files),49)
        for file in files:
            for link in re.findall(r"\]\(([^)\s]+)\)",file.read_text(encoding="utf-8")):
                dest=link.split("#",1)[0]
                if not dest or re.match(r"^(https?:|mailto:|data:)",dest,re.I): continue
                with self.subTest(file=str(file.relative_to(ROOT)),link=link):
                    target=(file.parent/dest).resolve()
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.exists())
    def test_2014_routes_and_hosted_scope(self):
        s=read("adapters/5e-srd51/ADAPTER.md")
        self.assertNotIn("RC-EN-0.2",s)
        self.assertIn("available candidate adapter or Unknown System Discovery",s)
        self.assertIn("../../multiplayer/HOSTED-PLAY.md",s)
        self.assertIn("one-human-host route",s)
    def test_daggerheart_procedure_specificity(self):
        s=read("adapters/dh-srd20/ADAPTER.md")
        for needle in ["clear-Stress/gain-Hope","cancel one for one","normally return spotlight to the PCs","natural 20 on an adversary reaction automatically succeeds"]:
            self.assertIn(needle,s)
    def test_2024_ruling_consent(self):
        self.assertIn("agree on a bounded provisional ruling before resolving",read("adapters/5e-srd521/ADAPTER.md"))
    def test_brancalonia_english_companion_routing(self):
        self.assertIn("culture-en/INDEX.json",read("adapters/brancalonia-5e2014/ADAPTER.md"))

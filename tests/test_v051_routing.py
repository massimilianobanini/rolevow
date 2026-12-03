"""Cross-document regression, not an LLM transcript or rules certification."""
from pathlib import Path
import json
import re
import unittest
ROOT=Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding="utf-8")
class RoutingV051(unittest.TestCase):
    def test_registry_and_modes(self):
        rows=json.loads(read("parity/PROFILE-REGISTRY.json"))["profiles"]
        self.assertEqual(len(rows),33)
        self.assertEqual(len({r["id"] for r in rows}),33)
        self.assertEqual({r["id"] for r in rows},{p.parent.name for p in ROOT.glob("adapters/*/QUICKSTART.md")})
        for row in rows:
            with self.subTest(id=row["id"]):
                for key in ("quickstart","adapter"):
                    self.assertTrue((ROOT/row[key]).is_file())
                line=next(l for l in read("SYSTEM-QUICKSTARTS.md").splitlines() if row["quickstart"] in l)
                self.assertTrue(line.endswith("| "+row["mode"]+" |"))
                self.assertIn(row["quickstart"],read("CATALOGO-GDR.md"))
                self.assertIn(row["quickstart"],read("QUALE-GDR-SCEGLIERE.md"))
                if row["mode"]=="assist":
                    self.assertIn("not autonomous play",read(row["quickstart"]))
    def test_master_menu_dispatch(self):
        self.assertIn("6 — I WANT TO CREATE MY OWN RPG",read("BOOTSTRAP.md"))
        self.assertIn("7 — SOMETHING ELSE",read("BOOTSTRAP.md"))
        self.assertIn("Route 7 (Something else) — Learn to use AI",read("master/MASTER.md"))
        self.assertNotIn("Route 6 — Learn to use AI",read("master/MASTER.md"))
        self.assertIn("GDR Design Lab — create your own RPG (visible option 6)",read("master/MASTER.md"))
        self.assertIn("initial Design Lab prototype",read("RUNTIME-HOTFIX-V0.3.2.md"))
    def test_known_other_not_unknown(self):
        router=read("RUNTIME-HOTFIX-V0.3.2.md")
        self.assertIn("Other known profile",router)
        self.assertIn("Unknown / invented / unavailable system",router)
        self.assertIn("Never load all adapters",router)
        self.assertIn("not a known entry in SYSTEM-QUICKSTARTS.md",read("protocols/PROTOCOLS.md"))
        self.assertIn("An unresolved edition or unnamed Other is discovery",read("player/PLAYER.md"))
    def test_no_stale_availability(self):
        for p in ("README.md","BOOTSTRAP.md","START-HERE.md","player/PLAYER.md","master/MASTER.md","RUNTIME-HOTFIX-V0.3.2.md","SYSTEM-SUPPORT.md","KNOWN-LIMITATIONS.md"):
            with self.subTest(path=p):
                s=read(p)
                self.assertIn("V0.5.1",s)
                self.assertNotIn("RC-EN-0.9",s)
                self.assertNotIn("README-only public repository",s)
                self.assertNotIn("not yet publicly available",s)
    def test_active_terms_not_activated_by_patch(self):
        self.assertIn("NOT ACTIVE",read("guarantee/ACTIVATION-1.1.md"))
        self.assertIn("€20 monthly / €100 lifetime all-in limits",read("README.md"))
        self.assertIn("not an independently verified market claim",read("README.md"))

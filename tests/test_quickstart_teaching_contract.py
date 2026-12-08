"""Offline structural checks, not a model or RAW accuracy benchmark."""
import re
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MARK = "TUTOR-QUICKSTART-P0"
def read(path):
    return (ROOT / path).read_text(encoding="utf-8")
class QuickstartTeaching(unittest.TestCase):
    def test_all_profiles_have_teaching_hooks(self):
        paths = list((ROOT / "adapters").glob("*/ADAPTER.md"))
        self.assertGreaterEqual(len(paths), 34)
        for path in paths:
            with self.subTest(path=path):
                self.assertIn(MARK, path.read_text(encoding="utf-8"))
    def test_shared_contract(self):
        for path in ("core/CORE.md", "player/PLAYER.md", "START-HERE.md", "SYSTEM-QUICKSTARTS.md", "SYSTEM-SUPPORT.md", "RUNTIME-HOTFIX-V0.3.2.md"):
            self.assertIn(MARK, read(path), path)
        self.assertNotIn(MARK, read("BOOTSTRAP.md"))
    def test_7th_sea_resolution(self):
        s = read("adapters/7th-sea-2e/ADAPTER.md")
        for term in ("single Risk", "Action Sequence", "Dramatic Sequence", "Quirk", "Hubris", "Virtue", "Hero Points", "Danger Pool", "purchase", "approach", "Brute", "maneuvers"):
            self.assertIn(term, s)
        for path in ("adapters/7th-sea-2e/PROCEDURE.md", "adapters/7th-sea-2e/QUICKSTART.md"):
            self.assertIn(MARK, read(path))
    def test_v06_scope_consistency(self):
        s = read("core/CORE.md")
        self.assertIn("PUBLIC TECHNICAL PLAYTEST V0.6", s)
        self.assertIn("33 scoped game entry paths", s)
        self.assertIn("table assistance is not autonomous play", s)
        self.assertIn("never offer or activate graphical rendering", s)
        self.assertNotIn("supports only solo play with D&D 5e 2014", s)
        self.assertNotIn("Do not activate advanced graphics until English UI is verified", s)
    def test_regression_status(self):
        s = read("tests/QUICKSTART-TEACHING-REGRESSION.md")
        self.assertIn("NOT_RUN", s)
        self.assertEqual(len(re.findall(r"\| Q\d{2} \|", s)), 18)
if __name__ == "__main__":
    unittest.main()

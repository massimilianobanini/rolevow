"""Offline structural and utility tests; not an actual-play or RAW benchmark."""
import copy
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "modules/integrita"))
import random_draw

class DrawTests(unittest.TestCase):
    def initial(self):
        return {"pool": ["W1", "W2", "W3", "B1", "B2"], "events": {}}

    def draw(self, state, event, n):
        return random_draw.draw(state, event, n, authorized=True, consent=True)

    def test_exact_draw_and_retry(self):
        state = self.initial()
        before = copy.deepcopy(state)
        with patch.object(random_draw.secrets, "randbelow", side_effect=[0, 3, 0]) as rng:
            first = self.draw(state, "E1", 3)
            self.assertEqual(first["record"]["selected"], ["W1", "B2", "W2"])
            self.assertEqual(first["state"]["pool"], ["W3", "B1"])
            self.assertEqual(rng.call_count, 3)
            replay = self.draw(first["state"], "E1", 3)
            self.assertTrue(replay["duplicate"])
            self.assertEqual(replay["state"], first["state"])
            self.assertEqual(replay["record"], first["record"])
            self.assertEqual(rng.call_count, 3)
            with self.assertRaises(ValueError):
                self.draw(first["state"], "E1", 2)
        self.assertEqual(state, before)

    def test_real_rng_conservation(self):
        for i in range(20):
            state = self.initial()
            first = self.draw(state, f"A{i}", 3)
            second = self.draw(first["state"], f"B{i}", 2)
            result = first["record"]["selected"] + second["record"]["selected"]
            self.assertCountEqual(result, state["pool"])
            self.assertEqual(second["state"]["pool"], [])
            self.assertTrue(self.draw(second["state"], f"A{i}", 3)["duplicate"])

    def test_invalid_requests(self):
        state = self.initial()
        with patch.object(random_draw.secrets, "randbelow") as rng:
            for n in (0, 6, True, 1.5):
                with self.assertRaises(ValueError):
                    self.draw(state, "X", n)
            with self.assertRaises(ValueError):
                self.draw({"pool": ["W1", "W1"], "events": {}}, "X", 1)
            with self.assertRaises(ValueError):
                random_draw.draw(state, "X", 1, authorized=True)
            with self.assertRaises(ValueError):
                random_draw.draw(state, "X", 1, consent=True)
            rng.assert_not_called()

    def test_probability(self):
        p = random_draw.probability_at_least
        self.assertEqual(p(5, 3, 1, 1), Fraction(3, 5))
        self.assertEqual(p(5, 3, 2, 1), Fraction(9, 10))
        self.assertEqual(p(5, 3, 3, 1), 1)
        self.assertEqual(p(5, 2, 3, 2), Fraction(3, 10))
        self.assertEqual(p(5, 2, 4, 2), Fraction(3, 5))
        self.assertEqual(p(6, 3, 3, 3), Fraction(1, 20))
        self.assertEqual(p(6, 3, 4, 3), Fraction(1, 5))
        self.assertEqual(p(3, 2, 2, 2), Fraction(1, 3))
        self.assertEqual(p(0, 0, 0, 0), 1)
        with self.assertRaises(ValueError):
            p(5, 3, 6, 1)

class OnboardingContract(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_routes(self):
        marker = "ONBOARDING-RUNTIME-P0"
        for path in ("core/CORE.md", "player/PLAYER.md", "SYSTEM-QUICKSTARTS.md", "START-HERE.md", "RUNTIME-HOTFIX-V0.3.2.md"):
            self.assertIn(marker, self.read(path))
        self.assertNotIn(marker, self.read("BOOTSTRAP.md"))
        for adapter in ("brancalonia-5e2014", "sine-requie", "l5r-5e-2018", "dh-srd20", "numenera", "not-the-end", "7th-sea-2e"):
            self.assertIn(marker, self.read(f"adapters/{adapter}/ADAPTER.md"))

    def test_text_only_contract(self):
        s = self.read("core/CORE.md")
        self.assertIn("RoleVow remains text-only", s)
        self.assertIn("never a graphics engine", s)

    def test_regression_scope(self):
        s = self.read("tests/QUICKSTART-TEACHING-REGRESSION.md")
        for i in range(1, 17):
            self.assertIn(f"| O{i:02d} |", s)
        self.assertIn("NOT_RUN", s)

if __name__ == "__main__":
    unittest.main()

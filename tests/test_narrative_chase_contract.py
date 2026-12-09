"""English text guardrails; no LLM, gameplay, or official-rule certification."""
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding="utf-8")
class NarrativeChase(unittest.TestCase):
    def test_core_guardrails(self):
        c=read("core/CORE.md")
        for marker in ("resolve spontaneous intent first",'no automatic "What do you do?"',
                       "Respect reaction/intervention windows before material effect",
                       "not only after blockage","explicit IC waiting may advance fictional time",
                       "Do not infer death, guilt, identity","No mandatory subplot",
                       "Certainty CANDIDATE/CANON is separate from lifecycle",
                       "discarding hypothesis cannot erase canonical fact",
                       "cumulatively implausible","not turn count or every scene change",
                       "Recap/resume never reapplies committed event",
                       "filters text AND metadata","role-switch authorization",
                       "one initially stationary side","No guaranteed secret persistence across chats"):
            with self.subTest(marker=marker): self.assertIn(marker,c)
    def test_chase_guardrails(self):
        c=read("protocols/CHASE.md")
        for marker in ("one side may initially be stationary","consult without advancing fiction",
                       "one authoritative textual position","pending actions and committed outcome IDs",
                       "DICE SOURCE LOCK","no unauthorized PC rolls or voluntary action for absent player",
                       "Vehicle carrying several actors moves once","per-observer sight/other localization",
                       "One participant leaving doesn't necessarily end whole chase",
                       "no invented complication to break tie","OOC clarification/resume is not a turn",
                       "including permitted bonus-action Dash","Count initial levels, not only new",
                       "provenance of remaining levels","without subtracting same level twice",
                       "no mid-chase reset","Original fallback, not RAW","No reproduced urban/wilderness tables",
                       "D&D 2014 / SRD 5.1","D&D 2024 / SRD 5.2.1",
                       "https://www.dndbeyond.com/sources/dnd/sae/dungeon-masters-guide"):
            with self.subTest(marker=marker): self.assertIn(marker,c)
        self.assertIn("count actually resolved Dashes once",read("adapters/5e-srd51/ADAPTER.md"))
        self.assertIn("without double subtraction",read("adapters/5e-srd521/ADAPTER.md"))
    def test_routing_and_independent_cases(self):
        self.assertIn("autonomous causal relevance",read("player/PLAYER.md"))
        self.assertIn("Salience is neither plot armor",read("master/MASTER.md"))
        self.assertIn("autonomous causal salience",read("V0.4-CANDIDATE.md"))
        self.assertIn("If CORE unavailable",read("START-HERE.md"))
        self.assertIn("Do not invent missing secrets",read("START-HERE.md"))
        self.assertIn("never pre-gate",read("RUNTIME-HOTFIX-V0.3.2.md"))
        self.assertNotIn("SHARED-TOOLS-P0",read("BOOTSTRAP.md"))
        s=read("tests/NARRATIVE-CHASE-REGRESSION.md")
        ids=re.findall(r"^\| ([NC]\d\d) \|",s,re.M)
        self.assertEqual(len(ids),44)
        self.assertEqual(len(set(ids)),44)
        self.assertIn("NOT_RUN",s)
        self.assertIn("NOT_RUN",read("KNOWN-LIMITATIONS.md"))
if __name__=="__main__":unittest.main()

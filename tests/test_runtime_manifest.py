"""Offline integrity inventory. Not a runtime gate or actual-play benchmark."""
import hashlib
import json
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def blob(path):
    data=(ROOT/path).read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()
REQUIRED=["BOOTSTRAP.md","START-HERE.md","RUNTIME-HOTFIX-V0.3.2.md","core/CORE.md","player/PLAYER.md","master/MASTER.md","SYSTEM-SUPPORT.md","SYSTEM-QUICKSTARTS.md","protocols/PROTOCOLS.md","RUNTIME-HOTFIX-V0.3.2-BASE.md","RUNTIME-HOTFIX-V0.3.3.md","RUNTIME-HOTFIX-V0.3.4.md","RUNTIME-HOTFIX-V0.3.5.md","RUNTIME-HOTFIX-V0.3.6.md","RUNTIME-V0.4-CANDIDATE.md","V0.4-CANDIDATE.md","protocols/CHASE.md","modules/INTEGRITA.md","modules/integrita/engine.py","modules/integrita/vault.py","modules/integrita/random_draw.py","modules/integrita/checkpoint.py","library/RULES-INDEX.json","library/RULES-LOOKUP.md","library/rules_lookup.py","parity/PROFILE-REGISTRY.json","parity/ADAPTER-V06-AUDIT.json","design-lab/MATH-LAB/SPEC.md","design-lab/MATH-LAB/START.md","design-lab/CREATIVE-TOOLS.md","design-lab/HOMEBREW-PROPOSALS.md","design-lab/TOOLS/math_lab.py","design-lab/TOOLS/project_io.py","design-lab/TOOLS/creative_tools.py","design-lab/TOOLS/rule_engine.py","fast-master/QUICK.md","fast-master/INTEGRATION.md","fast-master/MEMORY.md","fast-master/RECOVERY.md","fast-master/COMBAT.md","fast-master/IMPROVISE.md","fast-master/TOOLS/README.md","fast-master/TOOLS/integration_view.py","fast-master/TOOLS/memory_view.py","fast-master/TOOLS/improvise.py","fast-master/TOOLS/improvise_catalog.json","modules/PEE.md","multiplayer/HOSTED-PLAY.md","guarantee/TERMS.md"]
CHAIN=["RUNTIME-HOTFIX-V0.3.2-BASE.md","RUNTIME-HOTFIX-V0.3.3.md","RUNTIME-HOTFIX-V0.3.4.md","RUNTIME-HOTFIX-V0.3.5.md","RUNTIME-HOTFIX-V0.3.6.md","RUNTIME-V0.4-CANDIDATE.md","V0.4-CANDIDATE.md"]
class RuntimeManifest(unittest.TestCase):
    def test_manifest_exact_files(self):
        manifest=json.loads((ROOT/"library/RUNTIME-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["format"],"RV-RUNTIME-MANIFEST-1")
        self.assertEqual(manifest["pre_gate"],["BOOTSTRAP.md"])
        self.assertEqual(manifest["fast_live_narrative"],["BOOTSTRAP.md"])
        self.assertEqual(manifest["post_gate_order"],CHAIN)
        self.assertEqual(set(manifest["git_blobs"]),set(REQUIRED)|set(['library/sheet_check.py', 'library/calculators/partition-tools/calculator.py', 'library/calculators/partition-tools/LICENSE-NOTICE.md', 'library/calculators/partition-tools/README.md', 'design-lab/CORE.md', 'design-lab/ROUTER.md', 'design-lab/START.md', 'design-lab/HYBRID/START.md', 'design-lab/HYBRID/SPEC.md', 'design-lab/LITERARY/START.md', 'design-lab/EATING/START.md', 'design-lab/TOOLS/hybrid_check.py', 'design-lab/TOOLS/README.md', 'design-lab/EXAMPLES/HYBRID-PLAN.json', 'design-lab/EXAMPLES/HYBRID-PERCORSO.json', 'design-lab/EXAMPLES/LITERARY-CHIUSA.json', 'design-lab/EXAMPLES/EATING-ABBUFFATA.json', 'adapters/cyberpunk-red/NOTICE.md'])|set(['library/route_preflight.py', 'library/INDEPENDENT-ASSISTANCE.md', 'library/SETTING-ASSISTANCE.md', 'library/ORIGINAL-GENRE-PLAY.md', 'library/ADVENTURE-TOOLS.md', 'library/GENRE-CRAFT.md']))
        for path,sha in manifest["git_blobs"].items():
            with self.subTest(path=path):
                self.assertRegex(sha,r"^[0-9a-f]{40}$")
                self.assertTrue((ROOT/path).resolve().is_relative_to(ROOT))
                self.assertEqual(blob(path),sha)
    def test_no_preload(self):
        b=(ROOT/"BOOTSTRAP.md").read_text(encoding="utf-8")
        for marker in ("RUNTIME-MANIFEST.json","RULES-INDEX.json","random_draw.py","vault.py","math_lab.py"):
            self.assertNotIn(marker,b)
    def test_adapter_routes_share_audit_pins(self):
        audit=json.loads((ROOT/"parity/ADAPTER-V06-AUDIT.json").read_text())
        index=json.loads((ROOT/"library/RULES-INDEX.json").read_text())
        pins={f"adapters/{p['id']}/ADAPTER.md":p["reviewed_adapter"] for p in audit["profiles"]}
        self.assertEqual(len(pins),77)
        self.assertEqual(pins,{p["path"]:p["git_blob"] for p in index["profiles"]})
        for path,sha in pins.items(): self.assertEqual(blob(path),sha)
if __name__=="__main__":unittest.main()

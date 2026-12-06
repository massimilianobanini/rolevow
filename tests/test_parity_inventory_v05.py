"""Pinned source inventory, localized presentation and selective reference regressions.
Not a semantic/legal certification or a live-service test.
"""
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT/path).read_text(encoding="utf-8")
def blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()

class InventoryV05(unittest.TestCase):
    def test_all_pinned_targets_present(self):
        manifest=json.loads(read("parity/UPSTREAM-MANIFEST.json"))
        items=manifest["files"]
        self.assertEqual(len(items),361)
        self.assertEqual(len({x["source"] for x in items}),361)
        self.assertEqual(manifest["source_commit"],"6e99a0c1b1680f2e65de934dc3cdc237a27ada51")
        for x in items:
            with self.subTest(path=x["source"]):
                if x["status"]=="excluded-by-owner-no-graphics":
                    self.assertFalse((ROOT/x["target"]).exists(),x["target"])
                else:
                    self.assertTrue((ROOT/x["target"]).is_file(),x["target"])
                self.assertRegex(x["source_blob"],r"^[a-f0-9]{40}$")
                self.assertNotEqual(x["status"],"pending")
                if x["status"] in ("original-reference-staged-english-localization-pending","upstream-code-staged-localization-pending"):
                    self.assertEqual(blob((ROOT/x["target"]).read_bytes()),x["source_blob"])
    def test_33_distinct_routes(self):
        files=sorted(ROOT.glob("adapters/*/QUICKSTART.md"))
        self.assertEqual(len(files),33)
        catalog=read("CATALOGO-GDR.md")
        quick=read("SYSTEM-QUICKSTARTS.md")
        for p in files:
            with self.subTest(profile=p.parent.name):
                rel=p.relative_to(ROOT).as_posix()
                self.assertIn(rel,catalog)
                self.assertIn(rel,quick)
                self.assertTrue((p.parent/"ADAPTER.md").is_file())
                self.assertTrue(p.read_text(encoding="utf-8").strip())
        self.assertNotIn("Upstream only — English port pending",catalog)
    def test_all_brancalonia_index_segments(self):
        base=ROOT/"adapters/brancalonia-5e2014"
        index=json.loads((base/"SECTION-INDEX-V063.json").read_text(encoding="utf-8"))
        self.assertGreater(len(index),10)
        spec=importlib.util.spec_from_file_location("section_reader_v063",base/"tools/section_reader.py")
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for key,r in index.items():
            with self.subTest(section=key):
                data=(base/r["file"]).read_bytes()
                start,end=r["start_byte"],r["end_byte"]
                self.assertTrue(0<=start<end<=len(data))
                chunk=data[start:end]
                self.assertEqual(hashlib.sha256(chunk).hexdigest(),r["sha256"])
                self.assertEqual(module.read_section(key,base),chunk.decode("utf-8"))
    def test_design_lab_and_guarantee_gate(self):
        self.assertIn("Design Lab",read("master/MASTER.md"))
        self.assertIn("Design Lab",read("BOOTSTRAP.md"))
        self.assertIn("NOT ACTIVE",read("guarantee/ACTIVATION-1.1.md"))
        self.assertIn("candidate",read("guarantee/TERMS-1.1-CANDIDATE.md").lower())
    def test_text_projection_read_only(self):
        sys.path.insert(0,str(ROOT/"modules/pee_v04d"))
        from pee import SceneCombat
        scene=SceneCombat(kind="square",size=1.5,unit="m")
        for x in range(2):
            for y in range(2):
                scene.apply(f"cell-{x}-{y}","cell_set",authorized=True,at=[x,y,0],height_m=0)
        scene.apply("actor","actor_set",authorized=True,id="A",label="Explorer",at=[0,0,0],height_m=0)
        scene.apply("observe","observe_precise",authorized=True,id="A")
        before=scene.snapshot()
        view=scene.query("view",observer="A")
        data=json.loads(scene.query("player_json",observer="A"))
        self.assertEqual(data["view"],view)
        self.assertIn("last-observation projection",data["limits"])
        self.assertEqual(scene.snapshot(),before)

if __name__=="__main__":
    unittest.main()

"""Pinned adapter inventory and localization coverage, not gameplay certification."""
import hashlib
import json
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding="utf-8")
def blob(p):
    data=(ROOT/p).read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()
class AdapterConsolidation(unittest.TestCase):
    def test_inventory(self):
        audit=json.loads(read("parity/ADAPTER-V06-AUDIT.json"))
        rows=audit["profiles"]
        self.assertEqual(len(rows),33)
        self.assertEqual({x["id"] for x in rows},{p.parent.name for p in (ROOT/"adapters").glob("*/QUICKSTART.md")})
        table=read("SYSTEM-QUICKSTARTS.md")
        for row in rows:
            id=row["id"]
            self.assertEqual(blob(f"adapters/{id}/ADAPTER.md"),row["reviewed_adapter"])
            self.assertEqual(blob(f"adapters/{id}/QUICKSTART.md"),row["reviewed_quickstart"])
            self.assertRegex(table,rf"\(adapters/{re.escape(id)}/QUICKSTART\.md\)[^\n]*\|\s*{row['mode']}\s*\|")
            self.assertEqual(row["actual_play"],"not-validated")
            if row["upstream_mode"] is not None: self.assertEqual(row["upstream_mode"],row["mode"])
        self.assertNotIn("family-mixed-age",{x["id"] for x in rows})
    def test_culture_companions(self):
        base="adapters/brancalonia-5e2014/"
        source=json.loads(read(base+"SECTION-INDEX-V063.json"))
        en=json.loads(read(base+"culture-en/INDEX.json"))["sections"]
        self.assertEqual(len(source),66)
        self.assertEqual(len(en),66)
        self.assertEqual(set(en),set(source))
        ids=[]
        for key,row in en.items():
            self.assertEqual(row["source_sha256"],source[key]["sha256"])
            r=source[key]
            data=(ROOT/(base+r["file"])).read_bytes()[r["start_byte"]:r["end_byte"]]
            self.assertEqual(hashlib.sha256(data).hexdigest(),row["source_sha256"])
            original=set(re.findall(r"^\| ((?:C\d{2}|B37|R37)-\d+) \|",data.decode("utf-8"),re.M))
            english=re.findall(r"^\| ((?:C\d{2}|B37|R37)-\d+) \|",read(base+row["file"]),re.M)
            self.assertEqual(set(english),original)
            ids.extend(english)
        self.assertEqual(len(ids),669)
        self.assertEqual(len(set(ids)),669)
        audit=json.loads(read("parity/ADAPTER-V06-AUDIT.json"))
        self.assertEqual(len(audit["culture"]),10)
        for row in audit["culture"]:
            self.assertTrue(row["byte_identical"])
            self.assertEqual(blob(row["path"]),row["source_blob"])
    def test_master_kit(self):
        s=read("master/GM-SURVIVAL-KIT.md")
        self.assertEqual([int(x) for x in re.findall(r"^## (\d+)\.",s,re.M)],list(range(16)))
        self.assertIn("GM-SURVIVAL-KIT.md",read("master/MASTER.md"))
        self.assertIn("GM-SURVIVAL-KIT.md",read("README.md"))
        self.assertEqual(blob("master/KIT-DI-SOPRAVVIVENZA-MASTER.pdf"),"0190d25afdf63ff11c6336a72e1f989082882429")
    def test_graphics_offer_removed(self):
        s=read("adapters/four-against-darkness/ADAPTER.md")
        self.assertNotIn("Offer PEE text/graphics choice",s)
        self.assertIn("Do not offer graphical rendering",s)
if __name__=="__main__": unittest.main()

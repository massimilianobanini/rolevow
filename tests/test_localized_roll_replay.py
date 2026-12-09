"""Compatible private synthetic snapshots only; no live data."""
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"modules/integrita"))
from engine import Journal,digest

class LocalizedRollReplay(unittest.TestCase):
    def test_restore_upstream_reason_and_replay(self):
        j=Journal("synthetic","original",{"A":{"owner":"one","label":"A","resources":{"hp":{"value":5,"max":5}}}},revision_lock="a"*40)
        req=dict(event_id="event1",roll_id="roll1",actor="A",sides=6,count=2,source="OS_RANDOM",audience=["one"],base=0,consent=True,authorized=True)
        with patch("engine.secrets.randbelow",side_effect=[0,5]):
            receipt=j.record_roll(**req)
        data=j.snapshot()["data"]
        data["events"][0]["reason"]="tiro registrato con fonte dichiarata"
        snapshot={"data":data,"checksum":digest(data)}
        k=Journal.restore(snapshot,expected_system="original",expected_revision_lock="a"*40)
        before=k.snapshot()
        with patch("engine.secrets.randbelow") as rng:
            retry=k.record_roll(**req)
            self.assertTrue(retry["duplicate"])
            self.assertEqual(retry["roll"],receipt["roll"])
            for edit in ({"base":1},{"sides":8},{"roll_id":"other"},{"count":1},{"consent":False}):
                with self.assertRaises(ValueError):k.record_roll(**{**req,**edit})
            rng.assert_not_called()
        self.assertEqual(k.snapshot(),before)
        self.assertEqual(before,snapshot)

if __name__=="__main__":unittest.main()

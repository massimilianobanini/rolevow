"""Metadata compatibility; never a geometry or gameplay validation."""
import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"fast-master/TOOLS"))
from integration_view import resume_gate
from memory_view import Invalid
class SpatialDomains(unittest.TestCase):
    def state(self,name):
        return dict(campaign="c",session="s",system="original",edition="v1",profile="default",runtime="v06",domains={"core":{"authority":"core","revision":"r1"},name:{"authority":"space","revision":"s1"}},pending=False)
    def test_text_or_legacy_not_both(self):
        for name in ("spatial","pee"):
            data=self.state(name);before=copy.deepcopy(data)
            v=resume_gate(data,data,["core",name],private_master=True)
            self.assertEqual(v["status"],"metadata-match")
            self.assertFalse(v["advance_authorized"])
            self.assertEqual(data,before)
        self.assertEqual(resume_gate(self.state("pee"),self.state("spatial"),["core","spatial"],private_master=True)["status"],"required-domain-missing")
        both=self.state("spatial");both["domains"]["pee"]={"authority":"space","revision":"s1"}
        with self.assertRaises(Invalid):resume_gate(both,both,["core"],private_master=True)
        with self.assertRaises(Invalid):resume_gate(self.state("spatial"),self.state("pee"),["core","spatial","pee"],private_master=True)
if __name__=="__main__":unittest.main()

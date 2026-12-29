"""CP33 current-route machine gates; no actual-play or licence certification."""
import hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from library import route_preflight as pf
from library.rules_lookup import lookup_calculator,lookup_bibliography,lookup_generic_calculator

class CP33MLAGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index,cls.rows=pf.registry(ROOT)
    def route(self,k,**kw):
        r=self.rows[k]; args=dict(edition=r['edition'],requested_mode='assist',gate_passed=True,scope_confirmed=True,conditions_confirmed=True,root=ROOT);args.update(kw)
        return pf.check_route(k,**args)
    def test_inventory(self):
        self.assertEqual(len(self.rows),77)
        self.assertEqual(len(list(ROOT.glob('adapters/*/REFERENCES.md'))),78)
        self.assertNotIn('family-mixed-age',self.rows)
        for r in self.rows.values():pf.verified(ROOT,r)
    def test_new_routes_and_borg_are_assist_only(self):
        for r in self.index['profiles'][33:]+[self.rows['mork-borg']]:
            with self.subTest(profile=r['id']):
                self.assertEqual(r['entry_mode'],'assist')
                self.assertEqual(self.route(r['id'],requested_mode='play')['reason'],'assisted_only')
    def test_variant_and_host_gates(self):
        for k,variants in pf.VARIANTS.items():
            self.assertEqual(self.route(k)['reason'],'variant')
            for v in variants:self.assertEqual(self.route(k,variant=v)['status'],'CONSISTENT')
        self.assertEqual(self.route('mythic-gme-2e')['reason'],'host')
        self.assertEqual(self.route('mythic-gme-2e',host_profile='dnd_2014')['status'],'CONSISTENT')
    def test_nc_and_no_preload(self):
        for k,r in self.rows.items():
            if r['mode']=='NC_SA':self.assertEqual(self.route(k,requested_mode='play')['reason'],'noncommercial')
        self.assertEqual(pf.check_route('unknown',edition='unknown',requested_mode='play',root=Path('/not/available'))['reason'],'gate_or_scope')
        m=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(m['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(m['fast_live_narrative'],['BOOTSTRAP.md'])
        bootstrap=(ROOT/'BOOTSTRAP.md').read_bytes();self.assertLessEqual(len(bootstrap),24147)
        self.assertEqual(bootstrap.count('**P0 — fast entry without duplicate questions.**'.encode()),1)
    def test_scoped_bibliography(self):
        for k,r in self.rows.items():
            args=dict(expected_edition=r['edition'],gate_passed=True,scope_confirmed=True,root=ROOT)
            result=lookup_bibliography(k,trigger='deep_dive',**args)
            self.assertEqual(result['status'],'FOUND');self.assertFalse(result['content_returned']);self.assertFalse(result['external_access'])
            with self.assertRaises(ValueError):lookup_bibliography(k,trigger='ordinary',**args)
    def test_scoped_calculators(self):
        found=[]
        for k,r in self.rows.items():
            result=lookup_calculator(k,expected_edition=r['edition'],gate_passed=True,scope_confirmed=True,root=ROOT)
            if result['status']=='FOUND':found.append(k);self.assertFalse(result['applied']);self.assertFalse(result['roll_generated'])
        self.assertEqual(set(found),{'ars-magica-5e-standard','breathless-2e','everyone-is-john-2002','fate-of-cthulhu','pathfinder-2e-remaster','wildsea-basic-2023'})
        g=lookup_generic_calculator('gumshoe-one-2-one',gate_passed=True,scope_confirmed=True,root=ROOT);self.assertFalse(g['route_selected']);self.assertFalse(g['applied'])
    def test_public_evidence_status(self):
        self.assertTrue(all(r['english_validation']=='NOT_EVALUATED' for r in self.rows.values()))
        self.assertNotIn('It is published under the MÖRK BORG Third Party License.',(ROOT/'index.html').read_text())
    def test_differential_pin(self):
        source=self.index['source_commit'];self.assertEqual(source,'8ed072ce214519282445ee142dae423632ce8727')
        self.assertIn('ref: '+source,(ROOT/'.github/workflows/repository-stress.yml').read_text())
        self.assertIn('UPSTREAM="'+source+'"',(ROOT/'tests/compare_upstream.py').read_text())
        self.assertIn("UPSTREAM='"+source+"'",(ROOT/'tests/compare_living_world.py').read_text())
if __name__=='__main__':unittest.main()

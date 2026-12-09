"""Static contract and synthetic gross-cap regressions; not live eligibility or human play."""
from pathlib import Path
import unittest
from guarantee.manual_gate import decide
ROOT=Path(__file__).resolve().parents[1]
def read(p): return (ROOT/p).read_text(encoding="utf-8")
class V06Contracts(unittest.TestCase):
    def test_module_inventory(self):
        for folder,n in [('fast-master',17),('design-lab',58)]:
            files=[p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']
            self.assertEqual(len(files),n)
        self.assertTrue((ROOT/'design-lab/HOMEBREW-PROPOSALS.md').is_file())
    def test_routes(self):
        boot=read('BOOTSTRAP.md')
        for s in ('Flash ≤30','Quick ≤80','Composed ≤250','fast-master/QUICK.md','design-lab/ROUTER.md','design-lab/START.md','No graphical viewer'):
            self.assertIn(s,boot)
        self.assertIn('Resume my TTRPG',read('design-lab/START.md'))
        self.assertIn('MATH-LAB/START.md',read('design-lab/ROUTER.md'))
        self.assertIn('PLAYTEST/START.md',read('design-lab/ROUTER.md'))
        self.assertIn('No extra menus',read('design-lab/START.md'))
    def test_narrative_contract(self):
        core=read('core/CORE.md')
        for s in ('SCENE HANDOFF','DECISION READINESS','INDIRECT CONSEQUENCES','NPC AUTONOMY','DELAY / CALLBACK','BOUNDED NARRATIVE STATE','CHASE ROUTING','CANDIDATE/CANON','ACTIVE/DORMANT/RESOLVED/DISCARDED','filters text AND metadata'):
            self.assertIn(s,core)
        chase=read('protocols/CHASE.md')
        for s in ('No graphical engine','Proximity is not automatic capture','Count each effective Dash once','without subtracting same level twice','Original fallback, not RAW'):
            self.assertIn(s,chase)
        for id,year in [('5e-srd51','2014'),('5e-srd521','2024')]:
            self.assertIn('Pursuits — '+year,read(f'adapters/{id}/ADAPTER.md'))
    def test_gross_caps_and_fees(self):
        args=dict(action='RESERVE',paid=0,binding=0,month=0,net=100,gross=100,reserve=0,eligible=True,route=True,duplicate=False,earlier=False,intake=True,quote=True)
        for patch,want in [({},'RESERVE_NOW'),({'paid':1900,'month':1900,'gross':101},'RESERVE_QUEUE'),({'paid':9900,'gross':101},'STOP_LIFETIME'),({'gross':2001},'STOP_ROUTE_COST'),({'paid':9800,'binding':100,'gross':101},'STOP_LIFETIME'),({'duplicate':True},'STOP_DUPLICATE'),({'net':99},'STOP_NET')]:
            self.assertEqual(decide(**(args|patch)),want)
        self.assertIn('€20 gross calendar-month ceiling',read('guarantee/BUDGET-POLICY-2026-12-06.md'))
        self.assertIn('NOT ACTIVE',read('guarantee/TERMS-1.1-CANDIDATE.md'))
        self.assertNotIn('No monthly ceiling',read('guarantee/TERMS-1.1-CANDIDATE.md'))

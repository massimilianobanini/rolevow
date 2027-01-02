"""Finite arithmetic and post-gate contracts, not actual play."""
import importlib.util,itertools,unittest,sys,copy,json,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'library'))
from rules_lookup import lookup_generic_calculator,lookup_calculator
spec=importlib.util.spec_from_file_location('partition_tools',ROOT/'library/calculators/partition-tools/calculator.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def oracle(vals,bands):
    """Independent exhaustive enumeration of assignments to unlabeled bins."""
    best=0
    def walk(i,bins):
        nonlocal best
        if i==len(vals):
            best=max(best,sum(max((w for t,w in bands if b>=t),default=0) for b in bins));return
        walk(i+1,bins+[vals[i]])
        for k in range(len(bins)):
            new=list(bins);new[k]+=vals[i];walk(i+1,new)
    walk(0,[]);return best


class Partition(unittest.TestCase):
    def test_examples(self):
        for vals,bands,expected in [([1,7],[(10,1),(15,2)],0),([2,2,5,6,9,9],[(10,1)],3),([8,8,4,1],[(10,1)],1),([9,9,2,2],[(10,1)],2),([10,8,6,4,1],[(10,1)],2),([5,5,5],[(10,1),(15,2)],2),([],[(10,1)],0)]:
            with self.subTest(vals=vals,bands=bands):
                got=m.optimal_groups(vals,bands);self.assertEqual(got['score'],expected)
                self.assertEqual(sorted([i for g in got['groups'] for i in g['indices']]+got['unused']),list(range(len(vals))))
                self.assertTrue(got['optimal']);self.assertTrue(got['selection_required']);self.assertFalse(got['applied']);self.assertFalse(got['roll_generated'])
    def test_oracle(self):
        for n in range(7):
            for vals in itertools.combinations_with_replacement((1,4,7,10),n):
                for bands in (((10,1),),((10,1),(15,2)),((7,1),(12,3))):
                    self.assertEqual(m.optimal_groups(vals,bands)['score'],oracle(vals,bands),(vals,bands))
    def test_manual_choice_and_repeats(self):
        vals=[5,5,5,5];bands=[[10,1]];groups=[[0,3]];old=copy.deepcopy((vals,bands,groups))
        got=m.evaluate_groups(vals,bands,groups);self.assertEqual(got['unused'],[1,2]);self.assertEqual(got['score'],1)
        self.assertEqual((vals,bands,groups),old);self.assertEqual(m.optimal_groups(vals,bands)['score'],2)
    def test_invalid_inputs(self):
        for vals,bands in [([True],[(10,1)]),([0],[(10,1)]),([1]*13,[(10,1)]),([1],[]),([1],[(10,1),(10,2)]),([1],[(15,2),(10,1)]),([1],[(10,2),(15,1)]),([1],[(True,1)]),([1],[(10,0)])]:
            with self.assertRaises(ValueError):m.optimal_groups(vals,bands)
    def test_invalid_groups(self):
        for groups in ([[0],[0]],[[0,0]],[[2]],[[True]], [[]],[[1]]):
            with self.assertRaises(ValueError):m.evaluate_groups([10,2],[(10,1)],groups)
    def test_bound(self):
        self.assertEqual(m.optimal_groups([10]*12,[(10,1)])['score'],12)
    def test_repeat_deterministic(self):
        vals=[2,2,5,6,9,9]; bands=[(10,1),(15,2)];a=m.optimal_groups(vals,bands)
        for _ in range(20):self.assertEqual(m.optimal_groups(vals,bands),a)
    def test_priority(self):
        scores={'A':4,'B':3,'V':3,'S':5};eligible=['A','B','V'];self.assertEqual(m.priority_view(scores,eligible)['candidates'],['A']);scores['A']-=2
        r=m.priority_view(scores,eligible);self.assertEqual(r['candidates'],['B','V']);self.assertTrue(r['tie_policy_required']);self.assertEqual(scores['S'],5)
        self.assertEqual(m.priority_view({'A':0},['A'])['candidates'],[])
        for args in [({'A':True},['A']),({'A':-1},['A']),({'A':1},['B']),({'A':1},['A','A'])]:
            with self.assertRaises(ValueError):m.priority_view(*args)
    def test_pairs(self):
        for mod,threshold in itertools.product((-3,0,4),(1,12,24,30)):
            ties=0
            for a,b in itertools.product(range(1,13),repeat=2):
                got=m.paired_comparison(a,b,sides=12,modifier=mod,threshold=threshold)
                self.assertEqual(got['total'],a+b+mod);self.assertEqual(got['comparison'],1 if a+b+mod>threshold else -1 if a+b+mod<threshold else 0)
                self.assertEqual(got['face_relation'],1 if a>b else -1 if a<b else 0);ties+=got['equal_faces'];self.assertFalse(got['applied']);self.assertFalse(got['roll_generated'])
            self.assertEqual(ties,12)
    def test_pairs_invalid(self):
        for a,b in ((0,3),(13,2),(True,1),(1,2.0)):
            with self.assertRaises(ValueError):m.paired_comparison(a,b,sides=12,modifier=0,threshold=10)
    def test_registry(self):
        r=lookup_generic_calculator('partition-tools',gate_passed=True,scope_confirmed=True);self.assertEqual(r['status'],'FOUND');self.assertFalse(r['applied']);self.assertFalse(r['route_selected']);self.assertFalse(r['roll_generated'])
        with self.assertRaises(ValueError):lookup_generic_calculator('partition-tools')
        with self.assertRaises(ValueError):lookup_generic_calculator('../partition-tools',gate_passed=True,scope_confirmed=True)
        self.assertEqual(lookup_calculator('7th-sea-2e',expected_edition='7th Sea / 2e Core',gate_passed=True,scope_confirmed=True)['status'],'NOT_AVAILABLE')
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            r=Path(t);(r/'library').mkdir();
            for path in ('library/RUNTIME-MANIFEST.json','library/RULES-INDEX.json','SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md'):shutil.copy2(ROOT/path,r/path)
            shutil.copytree(ROOT/'library/calculators/partition-tools',r/'library/calculators/partition-tools')
            self.assertEqual(lookup_generic_calculator('partition-tools',gate_passed=True,scope_confirmed=True,root=r)['status'],'FOUND')
            for filename in ('calculator.py','LICENSE-NOTICE.md'):
                p=r/'library/calculators/partition-tools'/filename;raw=p.read_bytes();p.write_bytes(raw+b'\n# tamper');
                with self.assertRaises(ValueError):lookup_generic_calculator('partition-tools',gate_passed=True,scope_confirmed=True,root=r)
                p.write_bytes(raw)
    def test_no_preload(self):
        data=json.loads((ROOT/'library/RUNTIME-MANIFEST.json').read_text());self.assertEqual(data['pre_gate'],['BOOTSTRAP.md']);self.assertEqual(data['fast_live_narrative'],['BOOTSTRAP.md']);self.assertFalse(any('partition-tools' in x for x in data['post_gate_order']))
    def test_contracts_and_modes(self):
        data=json.loads((ROOT/'library/RULES-INDEX.json').read_text());modes={p['id']:p['mode'] for p in data['profiles']}
        for a,mode in [('pokerole-2e','INDIPENDENTE_ASSISTITO'),('7th-sea-2e','INDIPENDENTE_ASSISTITO'),('cyberpunk-red','AUSILIO_ASSISTITO'),('daggerheart_srd20','LEGACY'),('blades-in-the-dark','SRD'),('dnd_2014','SRD'),('dnd_2024','SRD')]:self.assertEqual(modes[a],mode)
        self.assertIn('Do not generate official statistics',(ROOT/'adapters/pokerole-2e/ADAPTER.md').read_text())
        self.assertIn('do not spend a second slot',(ROOT/'adapters/5e-srd521/ADAPTER.md').read_text())
        self.assertIn('not specific permission for conversational AI',(ROOT/'adapters/cyberpunk-red/NOTICE.md').read_text())

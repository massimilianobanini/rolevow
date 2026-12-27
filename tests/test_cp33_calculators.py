"""CP33 exact local calculator regressions (not RAW or play certification)."""
import importlib.util,sys,unittest,ast
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import Counter
C=Path(__file__).resolve().parents[1]
paths={'ars':'adapters/ars-magica-5e-standard/math','breath':'adapters/breathless-2e/math','john':'adapters/everyone-is-john-2002/math','fate':'adapters/fate-of-cthulhu/math','pf':'adapters/pathfinder-2e-remaster/math','gum':'library/calculators/gumshoe-one-2-one'}
def load(k):
    spec=importlib.util.spec_from_file_location('cp03_'+k,C/paths[k]/'calculator.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
ars,breath,john,fate,pf,gum=map(load,paths)
class MathTests(unittest.TestCase):
    def test_ars_simple(self):self.assertEqual([ars.simple_die(i) for i in range(10)],[10,*range(1,10)])
    def test_ars_explosion(self):
        self.assertEqual(ars.stress_die([1,1,5],0).value,20);self.assertEqual(ars.stress_die([1,0],0).value,20)
    def test_ars_botch(self):
        s=ars.stress_die([0],3,[0,3,0]);self.assertEqual(s.botches,2);self.assertEqual(ars.stress_total(19,s),0)
        for n in range(7):
            self.assertEqual(sum(ars.botch_severity_probability(n,k) for k in range(n+1)),1)
    def test_ars_threshold(self):
        for n in range(4):
            for need in range(-2,100):
                p=ars.stress_success_probability(0,need,n)
                # Independent finite prefix enumeration with an exact tail from 7 ones.
                expected=F(sum(x>=need for x in range(2,10)),10)+ (F(9,10)**n/10 if need<=0 else 0)
                expected+=sum(F(sum(x*(2**k)>=need for x in range(2,11)),10**(k+1)) for k in range(1,7))+F(1,10**7)
                self.assertEqual(p,expected)
    def test_ars_xp(self):
        for kind in ['art','ability']:
            for xp in range(1000):
                s,r=ars.xp_score(xp,kind);self.assertEqual(ars.xp_required(s,kind)+r,xp);self.assertLess(xp,ars.xp_required(s+1,kind))
        self.assertEqual(ars.grant_xp(32,10,'ability',3),(32,0))
    def test_ars_invalid(self):
        for rolls,n,checks in [([1],0,[]),([0],2,[0]),([3,5],0,[]),([5],0,[0])]:
            with self.assertRaises(ValueError):ars.stress_die(rolls,n,checks)
    def test_breath_step(self):
        self.assertEqual(breath.step(4,-1),4);self.assertEqual(breath.step(12,1),12);self.assertEqual(breath.effective(8,'good'),10)
    def test_breath_distribution(self):
        for a,b in product(breath.DICE,repeat=2):
            c=Counter(max(x,y) for x,y in product(range(1,a+1),range(1,b+1)))
            self.assertEqual(breath.distribution([a,b]),{i:F(c[i],a*b) for i in range(1,max(a,b)+1)})
    def test_breath_check(self):
        p=breath.Participant('A','move',8,'good');r=breath.check([p],[5]);self.assertEqual(r['outcome'],'full');self.assertEqual(r['changes'][0]['new_rating'],6);self.assertEqual(p.rating,8)
    def test_breath_invalid(self):
        p=breath.Participant('A','move',8,grit=True)
        with self.assertRaises(ValueError):breath.check([p],[5])
        with self.assertRaises(ValueError):breath.check([p,p],[1,2])
    def test_breath_items(self):
        self.assertEqual(breath.item_use(4,False,1)['status'],'depleted');self.assertTrue(breath.item_use(6,False,3)['stressed']);self.assertEqual(breath.loot(6,1)['new_rating'],4)
    def test_john_probability(self):
        for skill,spent in product([True,False],range(9)):
            self.assertEqual(john.probability(skill,spent),F(sum(john.action(skill,spent,spent,d)['success'] for d in range(1,7)),6))
    def test_john_auction(self):
        balances={'A':7,'B':10};self.assertEqual(john.auction({'A':2,'B':2},balances)['status'],'tie_pending');self.assertEqual(john.auction({'A':2,'B':2},balances,tie_winner='B')['balances'],{'A':7,'B':8});self.assertEqual(balances,{'A':7,'B':10});self.assertEqual(john.auction({'A':None,'B':0},balances)['status'],'ruling_required')
    def test_john_invalid(self):
        with self.assertRaises(ValueError):john.action(True,8,7,5)
        with self.assertRaises(ValueError):john.auction({'A':1,'B':2},{'A':1,'B':2},tie_winner='A')
        self.assertEqual(john.score(3,4),12)
    def test_fate_distribution(self):
        self.assertEqual(sum(fate.distribution().values()),81);self.assertEqual(sum(fate.distribution(True).values()),6561)
        for active in (False,True):
            for delta in range(-5,6):self.assertEqual(sum(fate.probabilities(delta,0,active=active).values()),1)
    def test_fate_bands(self):self.assertEqual([fate.category(x) for x in [-1,0,1,2,3]],['failure','tie','success','success','style'])
    def test_fate_invalid(self):
        with self.assertRaises(ValueError):fate.resolve([1,1,1],3,2)
        with self.assertRaises(ValueError):fate.resolve([True,0,0,0],3,2)
    def test_pf_natural(self):
        self.assertEqual(pf.check(20,0,31),{'total':20,'degree':1});self.assertEqual(pf.degree(1,30,10),2);self.assertEqual(pf.degree(20,30,10),3)
    def test_pf_distribution(self):
        for mod,dc in product(range(-10,21),range(0,31)):
            self.assertEqual(sum(pf.distribution(mod,dc)),1)
    def test_pf_penalty(self):
        self.assertEqual([pf.attack_penalty(i,False) for i in range(5)],[0,-5,-10,-10,-10]);self.assertEqual([pf.attack_penalty(i,True) for i in range(5)],[0,-4,-8,-8,-8])
    def test_pf_invalid(self):
        with self.assertRaises(ValueError):pf.degree(21,0,10)
        with self.assertRaises(ValueError):pf.attack_penalty(1,1)
    def test_gum_challenge(self):
        self.assertEqual(gum.challenge([5],0,4,5,2),{'total':5,'band':'advance','unused':1,'advance_with_unused':True})
        self.assertEqual(gum.challenge([1,3],0,4,5,2)['band'],'hold')
    def test_gum_invalid(self):
        with self.assertRaises(ValueError):gum.challenge([5,1],0,4,5,2)
        with self.assertRaises(ValueError):gum.challenge([1],0,5,4,2)
    def test_gum_probabilities(self):self.assertEqual(gum.fixed_distribution(2,0,4,8),{'setback':F(3,36),'hold':F(18,36),'advance':F(15,36)})
    def test_offline_scope(self):
        for rel in paths.values():
            p=C/rel;self.assertIn('Optional metadata registered in RULES-INDEX.json',(p/'README.md').read_text());self.assertTrue((p/'LICENSE-NOTICE.md').is_file());tree=ast.parse((p/'calculator.py').read_text());mods=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]+[a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names];self.assertTrue(set(mods)<={'fractions','dataclasses','math','typing','collections','itertools'})
class WildWordsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=C/'adapters/wildsea-basic-2023/math/calculator.py'; spec=importlib.util.spec_from_file_location('cp08_wild_words',path);cls.wild=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.wild)
    def test_pool(self):
        self.assertEqual(self.wild.resolve_pool([6,4,4],1),{'kept':(4,4),'removed':(6,),'highest':4,'outcome':'conflict','twist':True}); self.assertEqual(self.wild.resolve_pool([6,6,3],2)['twist'],False)
    def test_invalid(self):
        for dice,cut in [([],0),([6],1),([0],0),([True],0),([1]*7,0),([3],-1),([2],False)]:
            with self.assertRaises(ValueError):self.wild.resolve_pool(dice,cut)
    def test_exact_distribution(self):
        for n in range(1,7):
            for cut in range(n):
                counts=Counter()
                for dice in product(range(1,7),repeat=n):
                    kept=sorted(dice)[:n-cut];h=kept[-1];counts[('disaster' if h<4 else 'conflict' if h<6 else 'triumph',any(kept[i]==kept[i-1] for i in range(1,len(kept))))]+=1
                actual=self.wild.distribution(n,cut);self.assertEqual(actual,{k:F(v,6**n) for k,v in counts.items()});self.assertEqual(sum(actual.values()),1)
    def test_all_guides_registered(self):
        for path in C.glob('adapters/*/math'):
            self.assertNotIn('Calculator disabled pending port.',(path.parent/'SOURCES.md').read_text())
            self.assertIn('Optional metadata registered in RULES-INDEX.json',(path/'README.md').read_text())
        self.assertIn('Felix Isaacs, Quillhound Studios, and Mythworks',(C/'adapters/wildsea-basic-2023/math/LICENSE-NOTICE.md').read_text())
if __name__=='__main__':unittest.main(verbosity=2)

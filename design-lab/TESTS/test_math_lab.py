import itertools, pathlib, sys, unittest
from fractions import Fraction as F
from collections import Counter
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design-lab'/'TOOLS'))
import math_lab as m
class MathLab(unittest.TestCase):
    def test_exact_enumeration(self):
        for n,s in [(1,2),(2,6),(3,6),(4,4),(2,20)]:
            for mode,f in [('sum',sum),('min',min),('max',max)]:
                with self.subTest(n=n,s=s,mode=mode):
                    c=Counter(f(a) for a in itertools.product(range(1,s+1),repeat=n))
                    self.assertEqual(m.dice(n,s,mode=mode),{k:F(v,s**n) for k,v in c.items()})
    def test_2d6(self):self.assertEqual(m.tail(m.dice(2,6),8),F(5,12))
    def test_mean(self):self.assertEqual(m.expected(m.dice(3,6)),F(21,2))
    def test_bonus(self):self.assertEqual(m.tail(m.dice(2,6,2),8),F(13,18))
    def test_bounds(self):self.assertEqual([m.tail(m.dice(1,6),t) for t in (0,7)],[1,0])
    def test_advantage(self):self.assertEqual(m.tail(m.dice(2,20,mode='max'),11),F(3,4))
    def test_disadvantage(self):self.assertEqual(m.tail(m.dice(2,20,mode='min'),11),F(1,4))
    def test_bands(self):self.assertEqual(m.bands(m.dice(1,6),[3,5]),[F(1,3)]*3)
    def test_bands_empty(self):self.assertEqual(m.bands(m.dice(1,6),[]),[1])
    def test_opposed(self):self.assertEqual(m.opposed(m.dice(1,6),m.dice(1,6)),{'win':F(5,12),'tie':F(1,6),'loss':F(5,12)})
    def test_opposed_asymmetric(self):
        a,b=m.dice(2,6,1),m.dice(1,10)
        self.assertEqual(m.opposed(a,b)['win'],sum(p*q for x,p in a.items() for y,q in b.items() if x>y))
    def test_damage(self):self.assertEqual(m.expected(m.damage(m.dice(1,6),'1/2',2)),F(5,6))
    def test_damage_no_hit(self):self.assertEqual(m.expected(m.damage(m.dice(2,6),0)),0)
    def test_independent(self):self.assertEqual(m.successes(['1/2']*3,2)['success'],F(1,2))
    def test_unequal(self):self.assertEqual(m.successes(['1/2','1/3'],2)['success'],F(1,6))
    def test_independent_zero(self):self.assertEqual(m.successes([0,1],0)['success'],1)
    def model(self):return {'initial':'ready','success':['win'],'steps':2,'transitions':{'ready':{'win':'1/2','tired':'1/2'},'tired':{'win':'1/4','tired':'3/4'},'win':{'win':1}}}
    def test_conditional(self):self.assertEqual(m.conditional(self.model())['success'],F(5,8))
    def test_conditional_zero(self):
        x=self.model();x['steps']=0;self.assertEqual(m.conditional(x)['success'],0)
    def test_conditional_mass(self):self.assertEqual(sum(m.conditional(self.model())['distribution'].values()),1)
    def test_conditional_nonabsorbing(self):
        x=self.model();x['transitions']['win']={'tired':1};self.assertEqual(m.conditional(x)['success'],F(1,8))
    def test_sim_repeat(self):self.assertEqual(m.monte_carlo(2,6,8,seed=12),m.monte_carlo(2,6,8,seed=12))
    def test_sim_exact(self):self.assertEqual(m.monte_carlo(2,6,8,seed=12)['exact'],F(5,12))
    def test_sim_all(self):self.assertEqual(m.monte_carlo(1,6,1,trials=100)['hits'],100)
    def test_sim_none(self):self.assertEqual(m.monte_carlo(1,6,7,trials=100)['hits'],0)
    def test_sim_interval(self):
        x=m.monte_carlo(2,6,8,seed=12);lo,hi=x['wilson95'];self.assertLess(lo,float(x['estimate']));self.assertGreater(hi,float(x['estimate']))
    def test_resource_positive(self):self.assertTrue(m.resource_path(0,2,5)['positive_repeatable_delta'])
    def test_resource_cap(self):self.assertEqual(m.resource_path(1,2,5,4)['values'],[1,3,4,4,4,4])
    def test_resource_stop(self):self.assertEqual(m.resource_path(5,-2,5)['blocked_at'],3)
    def test_resource_no_false_positive(self):self.assertFalse(m.resource_path(2,0,5)['positive_repeatable_delta'])
    def test_compare(self):self.assertEqual(m.analyze({'kind':'compare','a':{'n':1,'sides':20},'b':{'n':2,'sides':6},'targets':[8]})['rows'][0]['delta_b_minus_a'],F(5,12)-F(13,20))
    def test_large_dice(self):self.assertEqual(sum(m.dice(30,100).values()),1)
    def test_invalid_dice(self):
        for a in [(0,6),(1,1),(31,6),(True,6),(1,101)]:
            with self.subTest(a=a),self.assertRaises(m.Invalid):m.dice(*a)
    def test_invalid_probability(self):
        for p in [True,0.5,'1/0','-1/3','2','nan','1e-999999999']:
            # Exponent notation is disallowed before parsing.
            with self.subTest(p=p),self.assertRaises(m.Invalid):m.rational(p)
    def test_bad_mode(self):
        with self.assertRaises(m.Invalid):m.dice(1,6,mode='eval')
    def test_bad_bands(self):
        with self.assertRaises(m.Invalid):m.bands(m.dice(1,6),[2,2])
    def test_bad_distribution(self):
        with self.assertRaises(m.Invalid):m.tail({1:F(2)},1)
    def test_bad_transition(self):
        x=self.model();x['transitions']['ready']['win']='1/3'
        with self.assertRaises(m.Invalid):m.conditional(x)
    def test_unknown_state(self):
        x=self.model();x['transitions']['ready']={'missing':1}
        with self.assertRaises(m.Invalid):m.conditional(x)
    def test_bad_horizon(self):
        x=self.model();x['steps']=61
        with self.assertRaises(m.Invalid):m.conditional(x)
    def test_bad_trials(self):
        with self.assertRaises(m.Invalid):m.monte_carlo(30,6,20,trials=200000)
    def test_bad_cap(self):
        with self.assertRaises(m.Invalid):m.resource_path(5,2,2,4)
    def test_serialize(self):self.assertEqual(m.serialize(F(1,4)),{'fraction':'1/4','decimal':.25})
    def test_denominator_budget(self):
        x=self.model();x['transitions']['ready']={'win':'1/999999937','tired':'999999936/999999937'}
        x['transitions']['tired']={'win':'1/999999929','tired':'999999928/999999929'}
        with self.assertRaises(m.Invalid):m.conditional(x)
    def test_unrecognized_fields(self):
        with self.assertRaises(m.Invalid):m.analyze({'kind':'opposed','a':{'n':1,'sides':6},'b':{'n':1,'sides':6},'tie_is_win':True})

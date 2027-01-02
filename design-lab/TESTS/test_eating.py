import copy,json,sys,unittest
from collections import deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'TOOLS'))
import rule_engine as r
import project_io as io

def project():return json.loads((ROOT/'EXAMPLES/EATING-ABBUFFATA.json').read_text())
def terminal(s):return bool(s['abandoned'] or (s['chapter']==2 and s['turn']==4))
def oracle(s,a,inputs):
    if terminal(s):return None
    t=dict(s)
    if a=='leave':t['abandoned']=1
    elif a=='advance':
        if s['chapter']!=1 or s['turn']!=4:return None
        t.update(chapter=2,turn=0,flavor=3,last_power=0,last_outcome=0)
    elif a=='resolve':
        d,p=inputs['die'],inputs['power'];spent=int(p!=0)
        if s['turn']==4 or s['flavor']<spent:return None
        t['turn']+=1;t['flavor']-=spent;t['openings']+=spent;t['last_power']=p
        if d<=2:t['complications']+=1;t['last_outcome']=1
        elif d<=4:t['successes']+=1;t['costs']+=1;t['last_outcome']=2
        else:t['successes']+=1;t['last_outcome']=3
    else:raise AssertionError(a)
    return t

def exhaustive(spec):
    start=r.initial(spec);q=deque([start]);seen={io.canonical(start)};counts={'states':0,'comparisons':0,'terminal':0}
    actions=[('resolve',{'die':d,'power':p}) for d in (1,3,5) for p in range(4)]+[('advance',{}),('leave',{})]
    while q:
        s=q.popleft();counts['states']+=1;counts['terminal']+=int(terminal(s));scenes=(s['chapter']-1)*4+s['turn'];assert s['successes']+s['complications']==scenes and s['costs']<=s['successes'];assert 0<=s['flavor']<=3
        assert r.env_for(spec,s,{})['derived.terminal']==int(terminal(s))
        for a,inputs in actions:
            before=io.canonical(s);expected=oracle(s,a,inputs)
            try:actual=r.run_action(spec,s,a,inputs)
            except io.Invalid:actual=None
            assert actual==expected and before==io.canonical(s),(s,a,inputs,expected,actual)
            counts['comparisons']+=1
            if actual is not None and io.canonical(actual) not in seen:seen.add(io.canonical(actual));q.append(actual)
    return counts
class Eating(unittest.TestCase):
    def setUp(self):self.p=project();self.s=r.get_spec(self.p);self.c=r.start(self.p,'demo')
    def step(self,c,a='resolve',i=None):return r.step(self.p,c,'e'+str(len(c['events'])),a,{'die':5,'power':1} if i is None else i,expected_count=len(c['events']))
    def test_all_six_results_all_power_categories(self):
        for d in range(1,7):
            for p in range(4):
                inputs={'die':d,'power':p};a=r.run_action(self.s,self.c['state'],'resolve',inputs)
                self.assertEqual(a,oracle(self.c['state'],'resolve',inputs));self.assertEqual(a['last_outcome'],1+(d>=3)+(d>=5));self.assertEqual(a['flavor'],3-int(p>0))
    def test_representation_independent_and_unrecognized_inputs_rejected(self):
        # Representation never enters the numerical contract. Arbitrary names remain passive menu data.
        for label in ('pane reale','pane immaginato','gettone','parola inventata',''):
            p=copy.deepcopy(self.p);next(m for m in p['sections']['materials'] if m['id']=='eat-menu')['content']=label or 'Menu simbolico vuoto'
            c=r.start(p,'demo');self.assertEqual(r.step(p,c,'e0','resolve',{'die':3,'power':2},expected_count=0),self.step(self.c,i={'die':3,'power':2}))
        for extra in ('consumed','quantity','price','calories','speed','alcohol'):
            with self.assertRaises(io.Invalid):self.step(self.c,i={'die':3,'power':2,extra:1})
    def test_no_spend_and_no_food(self):
        c=self.c
        for _ in range(4):c=self.step(c,i={'die':1,'power':0})
        self.assertEqual(c['state']['flavor'],3);self.assertEqual(c['state']['complications'],4)
    def test_budget_and_chapter_gate(self):
        c=self.c
        with self.assertRaises(io.Invalid):self.step(c,'advance',{})
        for _ in range(3):c=self.step(c)
        with self.assertRaises(io.Invalid):self.step(c)
        c=self.step(c,i={'die':2,'power':0});self.assertEqual(c['state']['flavor'],0)
        with self.assertRaises(io.Invalid):self.step(c,i={'die':5,'power':0})
        c=self.step(c,'advance',{});self.assertEqual((c['state']['chapter'],c['state']['flavor']), (2,3))
        with self.assertRaises(io.Invalid):self.step(c,'advance',{})
    def test_retry_and_conflict(self):
        c=self.step(self.c);self.assertEqual(r.step(self.p,c,'e0','resolve',{'die':5,'power':1},expected_count=0),c)
        with self.assertRaises(io.Invalid):r.step(self.p,c,'e0','resolve',{'die':6,'power':1},expected_count=0)
        with self.assertRaises(io.Invalid):r.step(self.p,c,'e1','resolve',{'die':5,'power':1},expected_count=0)
    def test_save_resume_and_menu(self):
        c=self.step(self.c);p=r.save_trial(self.p,c);q=io.read_zip(io.make_zip(p));record=next(m for m in q['sections']['playtest'] if m['id']=='dl-trial-demo');restored=io.parse(record['content'].encode());self.assertEqual(restored,c)
        self.assertEqual(next(m for m in q['sections']['materials'] if m['id']=='eat-menu'),next(m for m in self.p['sections']['materials'] if m['id']=='eat-menu'))
        self.assertEqual(r.step(q,restored,'e1','resolve',{'die':6,'power':2},expected_count=1)['state']['flavor'],1)
    def test_ending_and_refusal(self):
        c=self.step(self.c,'leave',{});self.assertTrue(terminal(c['state']));self.assertEqual(c['state']['flavor'],3)
        with self.assertRaises(io.Invalid):self.step(c)
        c=self.c
        for chapter in range(2):
            for _ in range(4):c=self.step(c,i={'die':6,'power':0})
            if chapter==0:c=self.step(c,'advance',{})
        self.assertTrue(terminal(c['state']));self.assertEqual(c['state']['successes'],8)
        for a,i in [('advance',{}),('leave',{}),('resolve',{'die':1,'power':0})]:
            with self.assertRaises(io.Invalid):self.step(c,a,i)
    def test_invalid_inputs_and_consent(self):
        for d,p in ((0,0),(7,0),(1,4),(1,-1),(True,1),(1,False)):
            with self.assertRaises(io.Invalid):self.step(self.c,i={'die':d,'power':p})
        with self.assertRaises(io.Invalid):r.install(self.p,self.s,consent=False)
if __name__=='__main__':unittest.main()

import sys, unittest, json
from collections import deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'TOOLS'))
import rule_engine as r
import project_io as io

def project():return json.loads((ROOT/'EXAMPLES/LITERARY-CHIUSA.json').read_text())
def terminal(s):return s['turn']==2 or s['water']==0 or s['abandon']==1
def oracle(s,a):
    if terminal(s):return None
    t=dict(s);t['turn']+=1
    if a=='leave':t['abandon']=1
    elif a!='wait':
        recipient,n=a[:-1],int(a[-1]);
        if s[recipient] or s['water']<n:return None
        t[recipient]=n;t['water']-=n
    return t

def exhaustive(spec):
    start=r.initial(spec);q=deque([start]);seen={io.canonical(start)};counts={'states':0,'comparisons':0,'terminal':0}
    while q:
        s=q.popleft();counts['states']+=1;counts['terminal']+=int(terminal(s));assert s['clinic']+s['farm']+s['water']==2
        assert r.env_for(spec,s,{})['derived.terminal']==int(terminal(s))
        for a in spec['actions']:
            before=io.canonical(s);expected=oracle(s,a)
            try:actual=r.run_action(spec,s,a,{})
            except io.Invalid:actual=None
            assert actual==expected and before==io.canonical(s),(s,a,expected,actual)
            counts['comparisons']+=1
            if actual is not None and io.canonical(actual) not in seen:seen.add(io.canonical(actual));q.append(actual)
    return counts
class Literary(unittest.TestCase):
    def setUp(self):self.p=project();self.s=r.get_spec(self.p);self.c=r.start(self.p,'demo')
    def runseq(self,*actions):
        c=self.c
        for i,a in enumerate(actions):c=r.step(self.p,c,'e'+str(i),a,{},expected_count=i)
        return c
    def test_all_states_oracle(self):self.assertGreater(exhaustive(self.s)['comparisons'],50)
    def test_competing_outcomes(self):
        for a,expected in [(('clinic2',),(2,0)),(('farm2',),(0,2)),(('clinic1','farm1'),(1,1)),(('leave',),(0,0)),(('wait','wait'),(0,0))]:
            s=self.runseq(*a)['state'];self.assertEqual((s['clinic'],s['farm']),expected);self.assertTrue(terminal(s))
    def test_retry_and_custody(self):
        c=self.runseq('clinic1');self.assertEqual(r.step(self.p,c,'e0','clinic1',{},expected_count=0),c)
        with self.assertRaises(io.Invalid):r.step(self.p,c,'e1','clinic1',{},expected_count=1)
        self.assertEqual(c['state']['water'],1)
    def test_save_resume(self):
        c=self.runseq('farm1');p=r.save_trial(self.p,c);loaded=io.read_zip(io.make_zip(p));record=next(m for m in loaded['sections']['playtest'] if m['id']=='dl-trial-demo');restored=io.parse(record['content'].encode());self.assertEqual(restored,c)
        self.assertEqual(r.step(loaded,restored,'e1','clinic1',{},expected_count=1)['state']['water'],0)
    def test_explicit_opt_in(self):
        with self.assertRaises(io.Invalid):r.install(self.p,self.s,consent=False)
        c=self.runseq('leave')
        with self.assertRaises(io.Invalid):r.step(self.p,c,'e1','clinic1',{},expected_count=1)

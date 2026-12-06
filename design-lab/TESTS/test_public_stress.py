"""Seeded synthetic stress checks, no real projects or private fixtures."""
import copy, itertools, random, unittest
from collections import Counter
from fractions import Fraction
from test_rule_engine import fixture, op, ref
from test_project_io import current
import project_io as p, rule_engine as r, math_lab as m, playtest as t, export_kit as e

class RandomStress(unittest.TestCase):
 def test_dice_against_bruteforce_120(self):
  rng=random.Random(20261205)
  for i in range(120):
   n,sides,bonus,mode=rng.randint(1,4),rng.randint(2,8),rng.randint(-5,5),rng.choice(['sum','min','max'])
   oracle=Counter({'sum':sum,'min':min,'max':max}[mode](v)+bonus for v in itertools.product(range(1,sides+1),repeat=n))
   expected={k:Fraction(v,sides**n) for k,v in oracle.items()}
   with self.subTest(i=i):self.assertEqual(m.dice(n,sides,bonus,mode),expected)
 def test_independent_probabilities_100(self):
  rng=random.Random(84)
  for i in range(100):
   probs=[Fraction(rng.randint(0,5),5) for _ in range(rng.randint(1,8))];k=rng.randint(0,len(probs));total=Fraction(0)
   for bits in itertools.product((0,1),repeat=len(probs)):
    if sum(bits)<k:continue
    q=Fraction(1)
    for bit,x in zip(bits,probs):q*=x if bit else 1-x
    total+=q
   with self.subTest(i=i):self.assertEqual(m.successes([str(x) for x in probs],k)['success'],total)
 def test_random_faro_trials_100(self):
  rng=random.Random(915);q,s=fixture();q=r.install(q,s,consent=True)
  for i in range(100):
   ck=r.start(q,'trial'+str(i));remaining=6;light=0;count=0
   for j in range(8):
    cost=rng.randint(-1,5);before=p.canonical(ck)
    if 1<=cost<=3 and cost<=remaining:
     ck=r.step(q,ck,'e'+str(j),'accendi',{'potenza':cost},expected_count=count);remaining-=cost;light+=cost;count+=1
    else:
     with self.assertRaises(p.Invalid):r.step(q,ck,'e'+str(j),'accendi',{'potenza':cost},expected_count=count)
     self.assertEqual(p.canonical(ck),before)
    self.assertEqual(ck['state'],{'scorte':remaining,'luce':light})
   self.assertEqual(r.replay(q,ck)[1],ck['state'])
 def test_roundtrip_60_diverse_projects(self):
  rng=random.Random(55)
  for i in range(60):
   q=current();q['project_id']='stress-'+str(i);q['title']='Gioco '+str(i)+' — città';q['sections']['world'].append({'id':'world-'+str(i),'title':'Mondo','content':'🧭 '+str(rng.getrandbits(256))});q['pending'].append('verificare il prossimo passo')
   with self.subTest(i=i):self.assertEqual(p.canonical(p.read_md(p.make_md(q))),p.canonical(q));self.assertEqual(p.canonical(p.read_zip(p.make_zip(q))),p.canonical(q))
 def test_zip_mutations_240(self):
  rng=random.Random(602);q=current();original=p.make_zip(q)
  for i in range(240):
   raw=bytearray(original);index=rng.randrange(len(raw));raw[index]^=1<<rng.randrange(8)
   with self.subTest(i=i):
    try:out=p.read_zip(bytes(raw))
    except p.Invalid:continue
    self.assertEqual(p.canonical(out),p.canonical(q))
 def test_markdown_data_mutations_120(self):
  rng=random.Random(812);raw=p.make_md(current());start=raw.index(b'```json\n')+8;end=len(raw)-5
  for i in range(120):
   data=bytearray(raw);pos=rng.randrange(start,end);data[pos]^=1<<rng.randrange(8)
   with self.subTest(i=i):self.assertRaises(p.Invalid,p.read_md,bytes(data))
 def test_approval_is_snapshot(self):
  q=current();sel={'audience':'players','title':'Faro','rules':['a'],'sheets':[],'drafts':[]};view=e.preview(q,sel)
  for i in range(40):
   altered=copy.deepcopy(view);altered['files']['00-Leggimi.txt']+='modifica '+str(i);self.assertRaises(p.Invalid,e.make,q,altered,view['review_sha256'])

class WorkLimits(unittest.TestCase):
 def test_rule_count(self):
  q=current();q['decisions']=[{'id':str(i),'area':'regole','text':'x','status':'PROPOSTA','depends_on':[]} for i in range(5001)];self.assertRaises(p.Invalid,p.validate,q)
 def test_dependency_count(self):
  q=current();q['decisions'][0]['depends_on']=[str(i) for i in range(257)];self.assertRaises(p.Invalid,p.validate,q)
 def test_material_count(self):
  q=current();q['sections']['world']=[{'id':str(i),'title':'x','content':'x'} for i in range(2001)];self.assertRaises(p.Invalid,p.validate,q)
 def test_work_budget_partial(self):
  from unittest.mock import patch
  q,s=fixture();q=r.install(q,s,consent=True)
  with patch.object(t,'MAX_WORK',1):out=t.audit(q,invariants=[],terminal=[])
  self.assertIn('work-budget',out['limitations']);self.assertFalse(out['complete_within_formal_model']);self.assertNotIn('no-modeled-action',[x['kind'] for x in out['findings']]);self.assertEqual(out['attempts'],0)
 def test_aggregate_formula_budget(self):
  from unittest.mock import patch
  q,s=fixture()
  with patch.object(r,'MAX_FORMULA_NODES',2):self.assertRaises(p.Invalid,r.install,q,s,consent=True)

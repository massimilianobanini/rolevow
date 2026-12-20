"""Deterministic and OS-RNG stress cases for local code only, not LLM actual play."""
import copy,json,random,tempfile,unittest,sys,os
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
for d in ('tests','modules/integrita','fast-master/TOOLS','library'):sys.path.insert(0,str(ROOT/d))
import checkpoint as cp,random_draw as draw,memory_view as mem,rules_lookup as rules
from engine import Journal,digest,canonical
from test_integrita import init,event,resource

class CheckpointBoundaries(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name);self.j=init();self.c={'campaign':'campaign','system':'system/edition','edition':'ed1','scene':'Door','location':'Tower','fiction_time':'evening','notes':'private','pending':None}
 def write(self,**kw):return cp.write_checkpoint(self.p,self.j.snapshot(),self.c,authorized=True,**kw)
 def read(self,cid,**kw):return cp.load_checkpoint(self.p,cid,authorized=True,**kw)
 def path(self,cid):return self.p/('checkpoint_'+cid+'.json')
 def forged(self,cid,mutate):
  # Recompute the public checksum deliberately to exercise schema checks, not authentication.
  b=json.loads(self.path(cid).read_bytes())['body'];mutate(b);new=digest(b);self.path(new).write_bytes(canonical({'id':new,'body':b}));return new
 def chain(self):
  a=self.write()['checkpoint_id'];self.j.commit(event(self.j,[resource(-1)],eid='e1'),authorized=True);return a,self.write(parent_id=a)['checkpoint_id']
 def test_limit_no_delete_and_full(self):
  c=self.write()['checkpoint_id'];original=c
  for i in range(1,32):
   self.c['scene']='Scene '+str(i);c=self.write(parent_id=c)['checkpoint_id']
  self.assertEqual(self.read(c)['verified_chain_length'],32);before={p.name:p.read_bytes() for p in self.p.glob('*.json')}
  self.c['scene']='New scene'
  with self.assertRaises(ValueError):self.write(parent_id=c)
  self.assertEqual(before,{p.name:p.read_bytes() for p in self.p.glob('*.json')})
  f=self.write(parent_id=c,full=True)['checkpoint_id'];self.assertEqual(self.read(f)['verified_chain_length'],1);self.assertEqual(self.read(original)['context']['scene'],'Door');self.assertEqual(len(list(self.p.glob('*.json'))),33)
  self.assertFalse(self.read(f)['earlier_history_verified'])
 def test_corrupted_head_preserves_parent(self):
  a,b=self.chain();self.path(b).write_bytes(self.path(b).read_bytes()[:-10]);
  with self.assertRaises(ValueError):self.read(b)
  self.assertEqual(self.read(a)['snapshot']['data']['events'],[])
 def test_rehashed_bad_patch_context(self):
  a,b=self.chain()
  for bad in (None,[],{'campaign':'campaign'},{**self.c,'edition':'ed2'}):
   c=self.forged(b,lambda body:body.update(context=bad))
   with self.subTest(bad=bad),self.assertRaises(ValueError):self.read(c)
  self.assertEqual(self.read(b)['snapshot'],self.j.snapshot())
 def test_rehashed_bad_base(self):
  a,b=self.chain()
  for v in (None,True,999):
   c=self.forged(b,lambda body:body['payload'].update(base_revision=v))
   with self.subTest(v=v),self.assertRaises(ValueError):self.read(c)
 def test_rehashed_bad_checksum(self):
  a,b=self.chain();c=self.forged(b,lambda body:body.update(target_checksum='0'*64))
  with self.assertRaises(ValueError):self.read(c)
 def test_duplicate_json_keys(self):
  a=self.write()['checkpoint_id'];p=self.path(a);s=p.read_text();p.write_text(s[:-1]+',"id":"'+a+'"}')
  with self.assertRaises(ValueError):self.read(a)
 def test_symlink_and_fifo_rejected(self):
  a=self.write()['checkpoint_id'];new='a'*64;self.path(new).symlink_to(self.path(a))
  with self.assertRaises((ValueError,OSError)):self.read(new)
  new='b'*64;os.mkfifo(self.path(new))
  with self.assertRaises((ValueError,OSError)):self.read(new)
 def test_valid_branch_independent(self):
  a=self.write()['checkpoint_id'];self.j.commit(event(self.j,[resource(-1)],eid='branch1'),authorized=True);b=self.write(parent_id=a)['checkpoint_id'];self.j=Journal.restore(self.read(a)['snapshot']);self.j.commit(event(self.j,[resource(-2)],eid='branch2'),authorized=True);c=self.write(parent_id=a)['checkpoint_id'];self.assertNotEqual(b,c);self.assertEqual(Journal.restore(self.read(b)['snapshot']).player_view('one')['actors']['A']['resources']['hp']['value'],9);self.assertEqual(Journal.restore(self.read(c)['snapshot']).player_view('one')['actors']['A']['resources']['hp']['value'],8)

class RollAndPool(unittest.TestCase):
 def test_100_actual_os_rolls_and_retry_after_restore(self):
  j=init();cases=[]
  for i in range(100):
   a=dict(event_id=f'e{i}',roll_id=f'r{i}',actor='A',sides=6,count=2,source='OS_RANDOM',audience=['one'],base=j.revision,authorized=True,consent=True)
   res=j.record_roll(**a);self.assertEqual(len(res['roll']['results']),2);self.assertTrue(all(1<=n<=6 for n in res['roll']['results']));cases.append((a,res))
  k=Journal.restore(j.snapshot());before=k.snapshot()
  with patch('engine.secrets.randbelow',side_effect=AssertionError('unexpected RNG')):
   for a,res in cases:
    r=k.record_roll(**a);self.assertTrue(r['duplicate']);self.assertEqual(r['roll'],res['roll'])
    with self.assertRaises(ValueError):k.record_roll(**{**a,'count':3})
  self.assertEqual(k.snapshot(),before)
 def test_corrupted_non_target_receipt_rejected_before_rng(self):
  # A non-target receipt must not silently carry corrupt history into a new draw.
  bads=[None,{'id':'prior','count':2,'selected':['A','A'],'source':'OS_RANDOM'},{'id':'wrong','count':1,'selected':['B'],'source':'OS_RANDOM'},{'id':'prior','count':True,'selected':['B'],'source':'OS_RANDOM'},{'id':'prior','count':1,'selected':['B'],'source':'MADE_UP'}]
  for bad in bads:
   state={'pool':['C','D'],'events':{'prior':bad}};before=copy.deepcopy(state)
   with self.subTest(bad=bad),patch('random_draw.secrets.randbelow',return_value=0) as rng:
    with self.assertRaises(ValueError):draw.draw(state,'new',1,authorized=True,consent=True)
    rng.assert_not_called();self.assertEqual(before,state)
 def test_authorized_reinsertion_remains_possible(self):
  state={'pool':['A','B'],'events':{}}
  with patch('random_draw.secrets.randbelow',return_value=0):
   a=draw.draw(state,'first',1,authorized=True,consent=True);self.assertEqual(a['record']['selected'],['A']);s=a['state'];s['pool'].insert(0,'A');b=draw.draw(s,'second',1,authorized=True,consent=True);self.assertEqual(b['record']['selected'],['A']);self.assertEqual(len(b['state']['events']),2)
   c=draw.draw(b['state'],'first',1,authorized=True,consent=True);self.assertTrue(c['duplicate']);self.assertEqual(c['state'],b['state'])
 def test_randomized_resource_transactions(self):
  rnd=random.Random(9217)
  for i in range(30):
   j=init();expected=10
   for k in range(50):
    v=rnd.randrange(-4,5);e=event(j,[resource(v)],eid=f'e{k}');before=j.snapshot()
    if 0<=expected+v<=10:
     j.commit(e,authorized=True);expected+=v;after=j.snapshot();self.assertTrue(j.commit(e,authorized=True)['duplicate']);self.assertEqual(j.snapshot(),after)
    else:
     with self.assertRaises(ValueError):j.commit(e,authorized=True)
     self.assertEqual(j.snapshot(),before)
    self.assertEqual(j.player_view('one')['actors']['A']['resources']['hp']['value'],expected)
   self.assertEqual(Journal.restore(j.snapshot()).snapshot(),j.snapshot())

class KnowledgePrivacy(unittest.TestCase):
 def test_1000_secret_variations_cannot_change_public_result(self):
  rnd=random.Random(11073)
  def row(id,kind,text,prov,audience):return dict(id=id,kind=kind,label=id,aliases=[],text=text,provenance=prov,audience=audience,status='none',source='scene1')
  public=[row('statement','statement','The mother points north','reported',['one']),row('notice','event','The trail is muddy','confirmed',['*'])]
  clean={'campaign':'c','revision':'r1','records':public};queries=[(v,t,m) for v in ('one','two',None) for t,m in [('', 'literal'),('north','literal'),('south','literal'),('protegge il son','flex'),('traiil','flex')]]
  expected=[mem.query(clean,campaign='c',revision='r1',viewer=v,term=t,mode=m,limit=1) for v,t,m in queries]
  for i in range(1000):
   hidden=row('truth'+str(i),'knowledge',f'The beast is south; secret {rnd.getrandbits(64)}','confirmed',[]);p={**clean,'records':public+[hidden]};k=rnd.randrange(len(queries));v,t,m=queries[k];self.assertEqual(mem.query(p,campaign='c',revision='r1',viewer=v,term=t,mode=m,limit=1),expected[k]);self.assertEqual(mem.query(p,campaign='c',revision='r1',private_master=True)['records'][-1]['text'],hidden['text'])
 def test_false_statement_not_objective_fact(self):
  r=dict(id='statement',kind='statement',label='Testimonianza',aliases=[],text='Nord',provenance='reported',audience=['one'],status='none',source='scene1');p={'campaign':'c','revision':'r1','records':[r]}
  self.assertEqual(mem.query(p,campaign='c',revision='r1',viewer='one')['records'][0]['provenance'],'reported')
  for v in ('confirmed','belief','rumor'):
   with self.assertRaises(mem.Invalid):mem.validate({**p,'records':[{**r,'provenance':v}]})

if __name__=='__main__':unittest.main()

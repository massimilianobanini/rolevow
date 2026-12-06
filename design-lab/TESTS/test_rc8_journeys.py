"""Data-path and local-tool integration tests; not conversational or human playtests."""
import copy, json, pathlib, re, sys, tempfile, unittest, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design-lab'/'TOOLS'))
import project_io as p, rule_engine as r, playtest as t, export_kit as e, creative_tools as c, math_lab as m
from test_rule_engine import fixture, op, ref
from test_creative_tools import material
from test_project_io import current

PROTOTYPES=re.findall(r'^## (\d+)\. ([^\n]+)\n(.+?)(?=\n## |\Z)',(ROOT/'design-lab/EXAMPLES/12-PROTOTIPI.md').read_text(),re.M|re.S)
class PrototypePersistence(unittest.TestCase):
 def exercise(self,number):
  n,title,body=next(x for x in PROTOTYPES if int(x[0])==number)
  q=current();q.update(project_id='prototype-'+n,title=title,goal='Bozza da provare',lineage=None,revision=0,rules_version='0.1.0',decisions=[{'id':'draft','area':'ME','status':'PROPOSTA','text':body.strip(),'depends_on':[]}],pending=['Decidere e approvare le regole'],resume={'last_decision':None,'next_step':'Rivedere la bozza','warnings':[]},sections={k:[] for k in p.KEYS},changelog=[])
  with tempfile.TemporaryDirectory() as d:
   md=pathlib.Path(d)/'Mio GDR.md';z=pathlib.Path(d)/'Backup.zip';p.export(q,md);loaded=p.read(md);p.export(loaded,z);self.assertEqual(p.read(z),q);self.assertEqual(loaded['decisions'][0]['status'],'PROPOSTA');self.assertEqual(loaded['resume']['next_step'],'Rivedere la bozza')
   v=p.fork(loaded,new_id='variant-'+n);self.assertEqual(v['decisions'],q['decisions']);self.assertEqual(v['mode'],'DESIGN');self.assertNotEqual(v['project_id'],q['project_id'])
 def test_fantasy(self):self.exercise(1)
 def test_horror(self):self.exercise(2)
 def test_investigative(self):self.exercise(3)
 def test_comedy(self):self.exercise(4)
 def test_scifi(self):self.exercise(5)
 def test_survival(self):self.exercise(6)
 def test_politics(self):self.exercise(7)
 def test_diceless(self):self.exercise(8)
 def test_gmless(self):self.exercise(9)
 def test_cards(self):self.exercise(10)
 def test_economy(self):self.exercise(11)
 def test_minimalist(self):self.exercise(12)

class EndToEnd(unittest.TestCase):
 def test_saved_trial_continues_after_fresh_read(self):
  q,s=fixture();q=r.install(q,s,consent=True);ck=r.start(q,'giorno');ck=r.step(q,ck,'e1','accendi',{'potenza':2},expected_count=0);q=r.save_trial(q,ck)
  with tempfile.TemporaryDirectory() as d:
   f=pathlib.Path(d)/'test.zip';p.export(q,f);loaded=p.read(f);record=next(x for x in loaded['sections']['playtest'] if x['id']=='dl-trial-giorno');resume=p.parse(record['content'].encode());second=r.step(loaded,resume,'e2','accendi',{'potenza':3},expected_count=1);self.assertEqual(second['state'],{'scorte':1,'luce':5});self.assertEqual(ck['state'],{'scorte':4,'luce':2})
 def test_saved_trial_and_kit_do_not_leak(self):
  q,s=fixture();q=r.install(q,s,consent=True);q=r.save_trial(q,r.start(q,'private-session'));sheet=material(q);sheet.update(c.binding(q));q=c.add(q,sheet,True)
  sel={'audience':'players','title':'Faro','rules':['a'],'sheets':[{'id':'m','fields':['hp'],'title':'Custode'}],'drafts':[]};restored=p.read_zip(p.make_zip(q));preview=e.preview(restored,sel);raw=e.make(restored,preview,preview['review_sha256']);import io
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   data=b'\n'.join(z.read(n) for n in z.namelist());self.assertNotIn(b'private-session',data);self.assertNotIn(b'Dato privato',data);self.assertNotIn(b'DL-PLAY-1',data)
 def test_old_checkpoint_stays_frozen_after_patch(self):
  q,s=fixture();q=r.install(q,s,consent=True);ck=r.start(q,'sessione');old=p.make_md(q);s=copy.deepcopy(s);s['actions']['accendi']['effects'][1]['expr']=0;new=r.install(q,s,consent=True);self.assertRaises(p.Invalid,r.replay,new,ck);self.assertEqual(r.replay(p.read_md(old),ck)[1],{'scorte':6,'luce':0})
 def test_math_and_audit_have_separate_evidence(self):
  q,s=fixture();q=r.install(q,s,consent=True);before=p.canonical(q);report=t.audit(q,invariants=[],terminal=[],depth=3);math=m.analyze({'kind':'dice','n':2,'sides':6,'target':8});self.assertEqual(str(math['success']),'5/12');self.assertEqual(report['spec_sha256'],r.fingerprint(r.get_spec(q)));self.assertEqual(p.canonical(q),before)

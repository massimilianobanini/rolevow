import copy, io, pathlib, sys, tempfile, unittest, zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'TOOLS'))
import export_kit as e
import project_io as p
import creative_tools as c
from test_project_io import current
from test_creative_tools import material

class ExportKit(unittest.TestCase):
 def setUp(self):
  self.p=c.add(current(),material(current()),True)
  self.s={'audience':'players','title':'Il faro','rules':['a'],'sheets':[{'id':'m','fields':['hp'],'title':'Custode'}],'drafts':[{'slot':'adventure','text':'Proteggete la luce.'}]}
 def review(self):return e.preview(self.p,self.s)
 def reject(self):
  with self.assertRaises(p.Invalid):self.review()
 def test_no_mutation(self):
  before=copy.deepcopy(self.p);s=copy.deepcopy(self.s);r=self.review();e.make(self.p,r,r['review_sha256']);self.assertEqual(self.p,before);self.assertEqual(self.s,s)
 def test_private_excluded(self):
  r=self.review();raw=e.make(self.p,r,r['review_sha256']);
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   data=b'\n'.join(z.read(n) for n in z.namelist());self.assertNotIn(b'Dato privato',data);self.assertNotIn(b'Solo Master',data);self.assertNotIn(b'Il mare',data);self.assertNotIn(b'PROGETTO.json',z.namelist());self.assertNotIn(b'Conseguenza narrativa',data)
 def test_player_private_field(self):self.s['sheets'][0]['fields'].append('secret');self.reject()
 def test_master_private_field(self):
  self.s['audience']='master';self.s['sheets'][0]['fields'].append('secret');r=self.review();self.assertIn('Dato privato',r['files']['03-Schede.txt']);self.assertIn('RISERVATO',r['files']['00-Leggimi.txt'])
 def test_proposed_rule(self):self.s['rules'].append('b');self.reject()
 def test_unknown_rule(self):self.s['rules']=['unknown'];self.reject()
 def test_duplicate_rule(self):self.s['rules']=['a','a'];self.reject()
 def test_dependency(self):
  self.p['decisions'].append(dict(id='dep',area='ME',status='DECISA',text='Seconda regola',depends_on=['a']));self.s['sheets']=[];self.s['rules']=['dep'];self.reject()
 def test_dependency_selected(self):
  self.p['decisions'].append(dict(id='dep',area='ME',status='DECISA',text='Seconda regola',depends_on=['a']));self.s['sheets']=[];self.s['rules']=['a','dep'];self.assertIn('Seconda regola',self.review()['files']['01-Regole-rapide.txt'])
 def test_master_slot(self):self.s['drafts']=[{'slot':'master_adventure','text':'Segreto'}];self.reject()
 def test_master_slot_ok(self):self.s['audience']='master';self.s['drafts']=[{'slot':'master_adventure','text':'Segreto'}];self.assertIn('09-Avventura-Master-RISERVATA.txt',self.review()['files'])
 def test_bad_audience(self):self.s['audience']='all';self.reject()
 def test_empty(self):self.s.update(rules=[],sheets=[],drafts=[]);self.reject()
 def test_empty_field(self):self.s['sheets'][0]['fields']=[];self.reject()
 def test_wrong_field(self):self.s['sheets'][0]['fields']=['x'];self.reject()
 def test_duplicate_field(self):self.s['sheets'][0]['fields']=['hp','hp'];self.reject()
 def test_duplicate_sheet(self):self.s['sheets'].append(self.s['sheets'][0]);self.reject()
 def test_stale_sheet(self):self.p['rules_version']='2.0.0';self.reject()
 def test_path_traversal(self):self.s['drafts'][0]['slot']='../../evil';self.reject()
 def test_extra_field(self):self.s['drafts'][0]['code']='evil';self.reject()
 def test_control(self):self.s['title']='A\x00B';self.reject()
 def test_bidi(self):self.s['title']='A\u202eB';self.reject()
 def test_long(self):self.s['drafts'][0]['text']='a'*(e.MAX_TEXT+1);self.reject()
 def test_wrong_approval(self):
  with self.assertRaises(p.Invalid):e.make(self.p,self.review(),'no')
 def test_changed_project(self):
  r=self.review();self.p['revision']+=1
  with self.assertRaises(p.Invalid):e.make(self.p,r,r['review_sha256'])
 def test_changed_private_project(self):
  r=self.review();self.p['sections']['campaign'][0]['content']='Altro'
  with self.assertRaises(p.Invalid):e.make(self.p,r,r['review_sha256'])
 def test_tampered_preview(self):
  r=self.review();r['files']['00-Leggimi.txt']='alterato'
  with self.assertRaises(p.Invalid):e.make(self.p,r,r['review_sha256'])
 def test_changed_selection(self):
  r=self.review();r['selection']['title']='Altro'
  with self.assertRaises(p.Invalid):e.make(self.p,r,r['review_sha256'])
 def test_wrong_audience_approval(self):
  r=self.review();self.s['audience']='master';rr=self.review()
  with self.assertRaises(p.Invalid):e.make(self.p,rr,r['review_sha256'])
 def test_deterministic(self):
  r=self.review();self.assertEqual(e.make(self.p,r,r['review_sha256']),e.make(self.p,r,r['review_sha256']))
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   f=pathlib.Path(d)/'kit.zip';p.write_new(f,b'originale');r=self.review()
   with self.assertRaises(FileExistsError):p.write_new(f,e.make(self.p,r,r['review_sha256']))
   self.assertEqual(f.read_bytes(),b'originale')
 def test_all_approved_slots(self):
  self.s['drafts']=[{'slot':k,'text':'Bozza approvata'} for k in e.SLOTS if k not in e.PRIVATE];r=self.review();self.assertEqual(len(r['files']),8)
 def test_reject_legacy(self):
  from test_validate import BASE
  with self.assertRaises(p.Invalid):e.preview(BASE,self.s)
 def test_version_in_output(self):self.assertIn(self.p['rules_version'],self.review()['files']['01-Regole-rapide.txt'])
 def test_private_ids_not_in_output(self):
  r=self.review();text='\n'.join(r['files'].values());self.assertNotIn(self.p['project_id'],text);self.assertNotIn(r['project_sha256'],text)

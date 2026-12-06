import copy, io, json, pathlib, sys, tempfile, unittest, warnings, zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'TOOLS'))
import project_io as p
from test_validate import BASE

def current():
 q=p.migrate(BASE);q['title']='Il faro — città';q['sections']['world']=[{'id':'w','title':'Città','content':'Il mare è calmo.\n```\n'}];q['sections']['campaign']=[{'id':'c','title':'Segreto','content':'Solo Master'}];return q

def repack(raw, transform):
 with zipfile.ZipFile(io.BytesIO(raw)) as z: content=[(i.filename,z.read(i)) for i in z.infolist()]
 out=io.BytesIO()
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  with zipfile.ZipFile(out,'w') as z:
   for name,value in transform(content): z.writestr(name,value)
 return out.getvalue()

class Persistence(unittest.TestCase):
 def test_migration(self):
  original=copy.deepcopy(BASE);q=p.migrate(BASE);self.assertEqual(BASE,original);self.assertEqual(q['decisions'],BASE['decisions']);self.assertEqual(q['rules_version'],BASE['rules_version']);self.assertEqual(q['revision'],BASE['revision']+1);self.assertTrue(q['resume']['warnings']);self.assertEqual(q['lineage']['sha256'],p.digest(p.canonical(BASE)))
 def test_migration_play(self):
  q=copy.deepcopy(BASE);q['mode']='PLAY';self.assertIn('do not resume',p.migrate(q)['resume']['warnings'][-1])
 def test_migration_double(self):
  with self.assertRaises(p.Invalid): p.migrate(current())
 def test_md_roundtrip(self): self.assertEqual(p.read_md(p.make_md(current())),current())
 def test_zip_roundtrip(self): self.assertEqual(p.read_zip(p.make_zip(current())),current())
 def test_determinism(self): self.assertEqual(p.make_zip(current()),p.make_zip(current()))
 def test_tampered_md(self):
  with self.assertRaises(p.Invalid): p.read_md(p.make_md(current()).replace(b'Solo Master',b'Alterazione'))
 def test_md_bad_header(self):
  with self.assertRaises(p.Invalid): p.read_md(b'# vecchio file libero')
 def test_zip_tampered(self):
  with self.assertRaises(p.Invalid): p.read_zip(repack(p.make_zip(current()),lambda c:[(k,v+b' ' if k=='PROGETTO.json' else v) for k,v in c]))
 def test_zip_extra(self):
  with self.assertRaises(p.Invalid): p.read_zip(repack(p.make_zip(current()),lambda c:c+[('evil.py',b'print(1)')]))
 def test_zip_traversal(self):
  with self.assertRaises(p.Invalid): p.read_zip(repack(p.make_zip(current()),lambda c:c+[('../evil',b'x')]))
 def test_zip_duplicate(self):
  with self.assertRaises(p.Invalid): p.read_zip(repack(p.make_zip(current()),lambda c:c+[c[0]]))
 def test_zip_missing(self):
  with self.assertRaises(p.Invalid): p.read_zip(repack(p.make_zip(current()),lambda c:c[:-1]))
 def test_zip_invalid(self):
  with self.assertRaises(p.Invalid): p.read_zip(b'garbage')
 def test_zip_oversized(self):
  with self.assertRaises(p.Invalid): p.read_zip(repack(p.make_zip(current()),lambda c:[(k,b'x'*(p.MAX+1) if k=='PROGETTO.json' else v) for k,v in c]))
 def test_duplicate_json(self):
  with self.assertRaises(p.Invalid): p.parse(b'{"a":1,"a":2}')
 def test_invalid_constants(self):
  for x in [b'NaN',b'Infinity',b'-Infinity',b'\xff']:
   with self.subTest(x=x),self.assertRaises(p.Invalid): p.parse(x)
 def test_duplicate_material(self):
  q=current();q['sections']['playtest']=copy.deepcopy(q['sections']['world'])
  with self.assertRaises(p.Invalid): p.validate(q)
 def test_validate_dependency_variants(self):
  for field,value in [('id','a'),('depends_on',['missing']),('status','inventato')]:
   q=current();q['decisions'][1][field]=value
   with self.subTest(field=field),self.assertRaises(p.Invalid): p.validate(q)
 def test_cycle(self):
  q=current();q['decisions'][1]['status']='DECISA';q['decisions'][0]['depends_on']=['b']
  with self.assertRaises(p.Invalid): p.validate(q)
 def test_long_chain(self):
  q=current();q['decisions']=[{'id':str(i),'area':'ME','status':'DECISA','text':'x','depends_on':[str(i-1)] if i else []} for i in range(1500)];self.assertEqual(p.validate(q),q)
 def test_fork(self):
  q=current();original=copy.deepcopy(q);f=p.fork(q,new_id='variant');self.assertEqual(q,original);self.assertEqual(f['decisions'],q['decisions']);self.assertEqual(f['sections']['campaign'],[]);self.assertEqual(f['sections']['playtest'],[]);self.assertEqual(f['project_id'],'variant');self.assertEqual(f['mode'],'DESIGN');self.assertEqual(f['revision'],0);self.assertEqual(f['lineage']['project_id'],q['project_id'])
 def test_fork_same_id(self):
  q=current()
  with self.assertRaises(p.Invalid): p.fork(q,new_id=q['project_id'])
 def test_diff(self):
  a=current();b=copy.deepcopy(a);b['decisions'][0]['text']='Altro';b['revision']+=1;out=p.compare(a,b);self.assertEqual(out['changed'],['a']);self.assertTrue(out['same_project']);self.assertFalse(out['identical'])
 def test_same_revision_divergent(self):
  a=current();b=copy.deepcopy(a);b['goal']='Altro';self.assertFalse(p.compare(a,b)['identical']);self.assertEqual(p.compare(a,b)['revision_a'],p.compare(a,b)['revision_b'])
 def test_same(self): self.assertTrue(p.compare(current(),current())['identical'])
 def test_io_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   for ext in ['.md','.zip','.json']:
    path=pathlib.Path(d)/('backup'+ext);q=current();p.export(q,path);before=path.read_bytes();self.assertEqual(p.read(path),q)
    with self.assertRaises(FileExistsError): p.export(q,path)
    self.assertEqual(path.read_bytes(),before)
 def test_old_requires_migration(self):
  with self.assertRaises(p.Invalid): p.make_md(BASE)
 def test_unknown_version(self):
  q=current();q['schema_version']='0.9'
  with self.assertRaises(p.Invalid): p.validate(q)
 def test_invalid_shape(self):
  for q in [None,[],{'schema_version':[]},{'schema_version':'0.2'}]:
   with self.subTest(q=q),self.assertRaises(p.Invalid): p.validate(q)
# Verify old Italian Markdown save remains readable after English localization.
class EnglishLocalizationCompatibility(unittest.TestCase):
 def test_legacy_markdown(self):
  q=current(); raw=p.make_md(q)
  self.assertIn(b"RoleVow",raw)
  legacy=raw.replace(p.INTRO.encode(),p.LEGACY_INTRO.encode(),1)
  self.assertEqual(p.read_md(legacy),q)
  self.assertEqual(p.read_md(raw),q)


if __name__=='__main__': unittest.main()

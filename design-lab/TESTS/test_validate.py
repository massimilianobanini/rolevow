import copy, json, unittest
from validate import validate
BASE={'schema_version':'0.1','project_id':'faro-demo','title':'Il faro','rules_version':'0.1.0','revision':1,'goal':'Cooperazione','mode':'DESIGN','decisions':[{'id':'a','area':'ME','status':'DECISA','text':'Spendere una risorsa','depends_on':[]},{'id':'b','area':'NA','status':'PROPOSTA','text':'Conseguenza narrativa','depends_on':['a']}],'pending':['scegliere conseguenza'],'changelog':[]}
class Tests(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate(BASE),[])
 def test_roundtrip(self): self.assertEqual(json.loads(json.dumps(BASE,ensure_ascii=False)),BASE)
 def test_invalid_variations(self):
  mutations=[lambda x:x.pop('project_id'),lambda x:x.update(schema_version='9'),lambda x:x.update(revision=-1),lambda x:x.update(rules_version='latest'),lambda x:x.update(mode='AUTO'),lambda x:x.update(extra='x'),lambda x:x['decisions'][0].update(status='OK'),lambda x:x['decisions'][1].update(id='a'),lambda x:x['decisions'][1].update(depends_on=['missing']),lambda x:x['decisions'][0].update(depends_on=['a']),lambda x:(x['decisions'][0].update(depends_on=['b']),x['decisions'][1].update(status='DECISA')),lambda x:x['decisions'][0].update(depends_on=['b'])]
  for i,mutate in enumerate(mutations):
   with self.subTest(case=i):
    d=copy.deepcopy(BASE); mutate(d); self.assertTrue(validate(d))
 def test_exclusion(self):
  d=copy.deepcopy(BASE);d['decisions'][1]['status']='ESCLUSA';self.assertFalse(validate(d))
 def test_no_mutation(self):
  d=copy.deepcopy(BASE);before=copy.deepcopy(d);validate(d);self.assertEqual(d,before)
if __name__=='__main__': unittest.main()

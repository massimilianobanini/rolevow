import copy, json, pathlib, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'TOOLS'))
import creative_tools as c
import project_io as io
from test_project_io import current

def material(p,kind='sheet',id='m'):
    m=dict(c.binding(p),kind=kind,id=id,title='Esempio')
    if kind=='sheet': m['fields']=[dict(id='hp',label='Salute',type='integer',value=5,private=False),dict(id='secret',label='Segreto',type='text',value='Dato privato',private=True)]
    elif kind=='talents':m['nodes']=[dict(id='a',title='Base',description='Inizia',requires=[]),dict(id='b',title='Avanzato',description='Prosegue',requires=['a']),dict(id='c',title='Alternativa',description='Prosegue',requires=['a'])]
    else:m.update(description='Nuova magia',requires=[],proposals=['Consuma una risorsa'])
    return m
class Creative(unittest.TestCase):
    def setUp(self):self.p=current()
    def test_preview_no_mutation(self):
        old=copy.deepcopy(self.p);self.assertTrue(c.check(self.p,material(self.p))['base_unchanged']);self.assertEqual(self.p,old)
    def test_add_no_consent(self):
        with self.assertRaises(io.Invalid): c.add(self.p,material(self.p))
    def test_add_play(self):
        self.p['mode']='PLAY'
        with self.assertRaises(io.Invalid):c.add(self.p,material(self.p),True)
    def test_add_preserves_rules(self):
        old=copy.deepcopy(self.p);q=c.add(self.p,material(self.p),True);self.assertEqual(self.p,old);self.assertEqual(q['decisions'],old['decisions']);self.assertEqual(q['rules_version'],old['rules_version']);self.assertEqual(q['revision'],old['revision']+1)
    def test_md_roundtrip(self):
        q=c.add(self.p,material(self.p),True);self.assertEqual(c.stored(io.read_md(io.make_md(q))),c.stored(q))
    def test_zip_roundtrip(self):
        q=c.add(self.p,material(self.p,'expansion'),True);self.assertEqual(io.read_zip(io.make_zip(q)),q)
    def test_duplicate(self):
        m=material(self.p);q=c.add(self.p,m,True)
        with self.assertRaises(io.Invalid):c.check(q,m)
    def test_cross_project(self):
        m=material(self.p);m['project_id']='other'
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_stale_version(self):
        m=material(self.p);self.p['rules_version']='2.0.0'
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_stale_rules_same_version(self):
        m=material(self.p);self.p['decisions'][0]['text']='Modificato'
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_stale_formal_spec(self):
        m=material(self.p);self.p['sections']['materials'].append(dict(id='dl-rule-engine-v1',title='Spec',content='changed'))
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_campaign_change_ok(self):
        m=material(self.p);self.p['sections']['campaign']=[];c.check(self.p,m)
    def test_sheet_bad_type(self):
        m=material(self.p);m['fields'][0]['value']=True
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_sheet_duplicate(self):
        m=material(self.p);m['fields'].append(m['fields'][0])
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_sheet_code_field(self):
        m=material(self.p);m['fields'][0]['code']='print(1)'
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_sheet_private(self):
        q=c.add(self.p,material(self.p),True);self.assertTrue(c.stored(q)['m']['fields'][1]['private'])
    def test_talent_root(self):self.assertEqual(c.eligible(material(self.p,'talents'),[]),['a'])
    def test_talent_next(self):self.assertEqual(c.eligible(material(self.p,'talents'),['a']),['b','c'])
    def test_talent_unknown(self):
        with self.assertRaises(io.Invalid):c.eligible(material(self.p,'talents'),['x'])
    def test_talent_unearned(self):
        with self.assertRaises(io.Invalid):c.eligible(material(self.p,'talents'),['b'])
    def test_talent_cycle(self):
        m=material(self.p,'talents');m['nodes'][0]['requires']=['b']
        with self.assertRaises(io.Invalid):c.validate_material(m)
    def test_talent_missing(self):
        m=material(self.p,'talents');m['nodes'][0]['requires']=['x']
        with self.assertRaises(io.Invalid):c.validate_material(m)
    def test_expansion_dependency(self):
        q=c.add(self.p,material(self.p,'expansion','a'),True);m=material(q,'expansion','b');m['requires']=['a'];r=c.add(q,m,True);self.assertEqual(len(c.stored(r)),2);self.assertEqual(r['decisions'],self.p['decisions'])
    def test_expansion_missing(self):
        m=material(self.p,'expansion');m['requires']=['x']
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_expansion_not_sheet(self):
        q=c.add(self.p,material(self.p,'sheet','a'),True);m=material(q,'expansion','b');m['requires']=['a']
        with self.assertRaises(io.Invalid):c.check(q,m)
    def test_expansion_stale_dep(self):
        q=c.add(self.p,material(self.p,'expansion','a'),True);q['rules_version']='2.0.0';m=material(q,'expansion','b');m['requires']=['a']
        with self.assertRaises(io.Invalid):c.check(q,m)
    def test_expansion_cycle_import(self):
        a=material(self.p,'expansion','a');a['requires']=['a'];self.p['sections']['expansions'].append(dict(id='dl6:a',title=a['title'],content=io.canonical(a).decode()));m=material(self.p,'expansion','b');m['requires']=['a']
        with self.assertRaises(io.Invalid):c.check(self.p,m)
    def test_material_wrong_container(self):
        m=material(self.p);self.p['sections']['expansions'].append(dict(id='dl6:m',title=m['title'],content=io.canonical(m).decode()))
        with self.assertRaises(io.Invalid):c.stored(self.p)
    def test_fork_stale_material(self):
        q=c.add(self.p,material(self.p,'expansion','a'),True);q=io.fork(q,new_id='forked');m=material(q,'expansion','b');m['requires']=['a']
        with self.assertRaises(io.Invalid):c.check(q,m)
    def test_index_complete(self):
        root=pathlib.Path(__file__).resolve().parents[1];index=json.loads((root/'BRANCHES/INDEX.json').read_text());self.assertEqual(len(index),14);self.assertEqual(len({x['id'] for x in index}),14);self.assertEqual(len({x['group'] for x in index}),4);self.assertTrue(all((root/x['file']).is_file() for x in index))

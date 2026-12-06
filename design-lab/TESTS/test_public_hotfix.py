"""Public hotfix regressions, entirely synthetic."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest, zipfile
from unittest.mock import patch
from test_project_io import current
from test_rule_engine import fixture
from test_playtest import cases
from test_creative_tools import material
import project_io as p, rule_engine as r, playtest as t, creative_tools as c, export_kit as e
TOOLS=pathlib.Path(__file__).resolve().parents[1]/'TOOLS'
class Hotfix(unittest.TestCase):
    def test_empty_regression_rejected(self):
        q,s=fixture();q=r.install(q,s,consent=True)
        with self.assertRaisesRegex(p.Invalid,'At least one regression case'): t.regress(q,[])
    def test_regression_budget(self):
        q,s=fixture();q=r.install(q,s,consent=True)
        with patch.object(t,'MAX_WORK',1), self.assertRaisesRegex(p.Invalid,'split'): t.regress(q,cases())
    def test_blank_sheet_value(self):
        q=current();m=material(q);m['fields'].append(dict(id='note',label='Note',type='text',value='  ',private=False));q=c.add(q,m,True);original=p.canonical(q)
        sel={'audience':'players','title':'Faro','rules':[],'sheets':[{'id':'m','fields':['note'],'title':'Custode'}],'drafts':[]}
        view=e.preview(q,sel);self.assertIn('Note: To be defined',view['files']['03-Sheets.txt']);self.assertEqual(original,p.canonical(q))
    def test_control_in_sheet_still_rejected(self):
        q=current();m=material(q);m['fields'].append(dict(id='note',label='Note',type='text',value='\x0b',private=False));q=c.add(q,m,True)
        sel={'audience':'players','title':'Faro','rules':[],'sheets':[{'id':'m','fields':['note'],'title':'Custode'}],'drafts':[]}
        self.assertRaises(p.Invalid,e.preview,q,sel)
    def test_math_only_without_site_packages_or_schemas(self):
        with tempfile.TemporaryDirectory() as d:
            folder=pathlib.Path(d)
            for name in ('math_lab.py','project_io.py'): shutil.copyfile(TOOLS/name,folder/name)
            request=folder/'req.json';request.write_text('{"kind":"dice","n":2,"sides":6,"target":8}')
            out=subprocess.run([sys.executable,'-S',str(folder/'math_lab.py'),str(request)],cwd=d,capture_output=True,text=True,timeout=20)
            self.assertEqual(out.returncode,0,out.stderr);self.assertEqual(json.loads(out.stdout)['result']['success']['fraction'],'5/12')
    def test_missing_dependency_clean_error(self):
        with tempfile.TemporaryDirectory() as d:
            folder=pathlib.Path(d);shutil.copyfile(TOOLS/'project_io.py',folder/'project_io.py');f=folder/'q.json';f.write_bytes(p.canonical(current()))
            out=subprocess.run([sys.executable,'-S',str(folder/'project_io.py'),'check',str(f)],cwd=d,capture_output=True,text=True,timeout=20)
            self.assertEqual(out.returncode,1);self.assertIn('jsonschema missing',out.stderr);self.assertNotIn('Traceback',out.stderr)
    def test_missing_schema_clean_error(self):
        with tempfile.TemporaryDirectory() as d:
            folder=pathlib.Path(d)/'TOOLS';folder.mkdir();shutil.copyfile(TOOLS/'project_io.py',folder/'project_io.py');f=folder/'q.json';f.write_bytes(p.canonical(current()))
            out=subprocess.run([sys.executable,str(folder/'project_io.py'),'check',str(f)],cwd=d,capture_output=True,text=True,timeout=20)
            self.assertEqual(out.returncode,1);self.assertIn('Project schema unavailable',out.stderr);self.assertNotIn('Traceback',out.stderr)
class CLIJourney(unittest.TestCase):
    def test_all_six_tools_in_clean_directory(self):
        with tempfile.TemporaryDirectory() as d:
            d=pathlib.Path(d)
            def write(name,obj):
                f=d/name;f.write_bytes(p.canonical(obj));return f
            def run(tool,*args,ok=True):
                out=subprocess.run([sys.executable,str(TOOLS/tool),*map(str,args)],cwd=d,capture_output=True,text=True,timeout=30)
                self.assertEqual(out.returncode==0,ok,(tool,args,out.stdout,out.stderr));return out.stdout
            q,s=fixture();source=write('progetto.json',q);spec=write('spec.json',s);game=d/'gioco.md'
            run('rule_engine.py','install',source,spec,game,ok=False);self.assertFalse(game.exists())
            run('rule_engine.py','install',source,spec,game,'--approved')
            a=d/'start.json';b=d/'step.json';saved=d/'backup.zip';restored=d/'ripreso.md';second=d/'step2.json'
            run('rule_engine.py','start',game,'prova',a)
            run('rule_engine.py','step',game,a,b,'e1','accendi','{"potenza":2}','--expected-count',0)
            run('rule_engine.py','save-trial',game,b,saved)
            run('project_io.py','check',saved);run('project_io.py','export',saved,restored)
            run('rule_engine.py','step',restored,b,second,'e2','accendi','{"potenza":3}','--expected-count',1)
            self.assertEqual(json.loads(second.read_text())['state'],{'scorte':1,'luce':5})
            run('rule_engine.py','step',restored,second,d/'blocked.json','e3','accendi','{"potenza":3}','--expected-count',2,ok=False);self.assertFalse((d/'blocked.json').exists())
            before=restored.read_bytes();run('project_io.py','export',saved,restored,ok=False);self.assertEqual(before,restored.read_bytes())
            req=write('regression.json',{'format':'DL-TEST-1','kind':'regression','cases':cases()})
            report=d/'report.json';run('playtest.py',game,req,'--output',report);self.assertEqual(json.loads(report.read_text())['passed'],2)
            req=write('math.json',{'kind':'dice','n':2,'sides':6,'target':8});self.assertEqual(json.loads(run('math_lab.py',req))['result']['success']['fraction'],'5/12')
            project=p.read(game);m=write('sheet.json',material(project));with_sheet=d/'scheda.md';run('creative_tools.py',game,m,'--save',with_sheet,'--approved')
            sel=write('selection.json',{'audience':'players','title':'Faro','rules':['a'],'sheets':[{'id':'m','fields':['hp'],'title':'Custode'}],'drafts':[]});view=d/'preview.json';kit=d/'kit.zip'
            run('export_kit.py','preview',with_sheet,sel,view);digest=json.loads(view.read_text())['review_sha256']
            run('export_kit.py','export',with_sheet,view,kit,'--approved-digest','0'*64,ok=False);self.assertFalse(kit.exists())
            run('export_kit.py','export',with_sheet,view,kit,'--approved-digest',digest)
            with zipfile.ZipFile(kit) as z: self.assertNotIn(b'Dato privato',b'\n'.join(z.read(n) for n in z.namelist()))

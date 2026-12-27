"""English local index/registry consistency, not a source or legal certificate."""
import hashlib,json,re,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'library'))
from rules_lookup import lookup

class RulesLookup(unittest.TestCase):
    def test_exact_routing_and_hashes(self):
        registry=json.loads((ROOT/'parity/PROFILE-REGISTRY.json').read_text())
        audit=json.loads((ROOT/'parity/ADAPTER-V06-AUDIT.json').read_text())
        index=json.loads((ROOT/'library/RULES-INDEX.json').read_text())
        self.assertEqual(index['format'],'RV-RULES-INDEX-1')
        entries=index['profiles']
        self.assertEqual(len(entries),77)
        self.assertEqual(len({p['id'] for p in entries}),77)
        self.assertEqual({(p['path'],p['entry_mode']) for p in entries},{(p['adapter'],p['mode']) for p in registry['profiles']})
        pins={f"adapters/{p['id']}/ADAPTER.md":p['reviewed_adapter'] for p in audit['profiles']}
        for p in entries:
            with self.subTest(p=p['id']):
                data=(ROOT/p['path']).read_bytes()
                blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()
                self.assertEqual(blob,p['git_blob'])
                self.assertEqual(blob,pins[p['path']])
                self.assertEqual(p['sha256'],hashlib.sha256(data).hexdigest())
                self.assertEqual(lookup(p['id'])['sha256'],hashlib.sha256(data).hexdigest())
                self.assertTrue((ROOT/p['notice']).is_file())
    def test_source_metadata_not_overstated(self):
        idx=json.loads((ROOT/'library/RULES-INDEX.json').read_text())
        known={p['id']:p['source_metadata'] for p in idx['profiles'] if p['source_metadata'] is not None}
        self.assertEqual(set(known),{'dnd_2014','dnd_2024','daggerheart_srd20','everyone-is-john-2002'})
        self.assertEqual(known['dnd_2014']['version'],'SRD 5.1')
        self.assertEqual(known['dnd_2024']['version'],'SRD 5.2.1')
        self.assertEqual(known['daggerheart_srd20']['license'],'DPCGL 2.0')
        for p in idx['profiles']:
            if p['mode']=='NC_SA':
                with self.assertRaises(ValueError): lookup(p['id'],'Runtime',scope_confirmed=True)
    def test_no_preload(self):
        b=(ROOT/'BOOTSTRAP.md').read_text()
        for item in ('RULES-INDEX.json','record_roll','math_lab.py','RUNTIME-MANIFEST.json'):
            self.assertNotIn(item,b)
if __name__=='__main__':unittest.main()

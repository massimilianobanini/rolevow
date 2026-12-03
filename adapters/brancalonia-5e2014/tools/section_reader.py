"""Optional local reader. Not the RoleVow runtime."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
def read_section(key, root=ROOT):
    root=Path(root); current=next((root/name for name in ('SECTION-INDEX-V063.json','SECTION-INDEX-V062.json','SECTION-INDEX-V061.json','SECTION-INDEX-V060.json','SECTION-INDEX-V059.json','SECTION-INDEX-V058.json','SECTION-INDEX-V057.json','SECTION-INDEX-V056.json','SECTION-INDEX.json') if (root/name).is_file()),root/'SECTION-INDEX.json')
    index=json.loads((current if current.is_file() else root/'SECTION-INDEX.json').read_text())
    if key not in index: raise KeyError(key)
    record=index[key]; path=(root/record['file']).resolve()
    if path.parent != (root/'culture').resolve() or path.suffix!='.md': raise ValueError('Path not permitted')
    with path.open('rb') as f:
        f.seek(record['start_byte']); chunk=f.read(record['end_byte']-record['start_byte'])
    if hashlib.sha256(chunk).hexdigest()!=record['sha256']: raise ValueError('Stale index or modified content')
    return chunk.decode('utf-8')
if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: python tools/section_reader.py BORGHI:0.44')
    print(read_section(sys.argv[1]),end='')

"""RC2 local persistence utility. No network, external code execution or archive extraction."""
import argparse, copy, hashlib, io, json, math, os, re, sys, tempfile, uuid, zipfile, zlib, stat
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
SCHEMAS={'0.1':'project.schema.json','0.2':'project-v02.schema.json'}
MAX=8*1024*1024
KEYS=('world','campaign','playtest','expansions','materials')
FILES={'PROGETTO.json','LEGGIMI.txt','MANIFEST.json'}
class Invalid(ValueError): pass

@lru_cache(maxsize=2)
def schema_validator(version):
    # Math-only operations use the bounded parser without a schema dependency.
    try:
        from jsonschema import Draft202012Validator
    except ImportError as e:
        raise Invalid('Project validation unavailable: jsonschema missing (see design-lab/requirements.txt)') from e
    try:
        schema=json.loads((ROOT/'SCHEMAS'/SCHEMAS[version]).read_text(encoding='utf-8'))
    except (OSError,ValueError) as e:
        raise Invalid('Project schema unavailable or unreadable: retrieve SCHEMAS from the same revision') from e
    return Draft202012Validator(schema)

def pairs(items):
    out={}
    for k,v in items:
        if k in out: raise Invalid('Duplicate JSON key: '+k)
        out[k]=v
    return out

def reject_constant(x): raise Invalid('Invalid numeric value')
def finite_float(x):
    n=float(x)
    if not math.isfinite(n): raise Invalid('Numeric value out of bounds')
    return n

def json_depth(data):
    stack=[(data,0)]
    while stack:
        value,depth=stack.pop()
        if depth>64: raise Invalid('Structure nested too deeply')
        if isinstance(value,dict):
            if any(type(k) is not str for k in value): raise Invalid('Non-string JSON keys')
            try:
                for k in value: k.encode('utf-8')
            except UnicodeError as e: raise Invalid('Invalid Unicode key') from e
            stack.extend((v,depth+1) for v in value.values())
        elif isinstance(value,list): stack.extend((v,depth+1) for v in value)
        elif type(value) not in (str,int,float,bool,type(None)): raise Invalid('Non-JSON type')
        elif isinstance(value,str):
            try: value.encode('utf-8')
            except UnicodeError as e: raise Invalid('Invalid Unicode text') from e
    return data
def parse(raw):
    if len(raw)>MAX: raise Invalid('File too large')
    try: return json_depth(json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=reject_constant,parse_float=finite_float))
    except Invalid: raise
    except (UnicodeError,ValueError,RecursionError) as e: raise Invalid('Unreadable JSON') from e

def read_bounded(path,limit=MAX):
    path=Path(path)
    if not stat.S_ISREG(path.stat().st_mode): raise Invalid('Regular file required')
    with path.open('rb') as f: raw=f.read(limit+1)
    if len(raw)>limit: raise Invalid('File too large')
    return raw

def parse_file(path,limit=MAX): return parse(read_bounded(path,limit))

def canonical(data):
    try: raw=json.dumps(json_depth(data),ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
    except (ValueError,TypeError,UnicodeError,RecursionError) as e: raise Invalid(str(e)) from e
    if len(raw)>MAX: raise Invalid('Project too large for this prototype')
    return raw

def digest(raw): return hashlib.sha256(raw).hexdigest()
def validate(p):
    if not isinstance(p,dict) or not isinstance(p.get('schema_version'),str) or p['schema_version'] not in SCHEMAS: raise Invalid('Unsupported save version')
    canonical(p)
    # Fail before potentially expensive schema checks on untrusted arrays.
    decisions=p.get('decisions')
    if isinstance(decisions,list):
        if len(decisions)>5000: raise Invalid('Too many rules for one project')
        edges=0
        for row in decisions:
            if isinstance(row,dict) and isinstance(row.get('depends_on'),list):
                n=len(row['depends_on']);edges+=n
                if n>256 or edges>50000: raise Invalid('Too many dependencies for one project')
    sections=p.get('sections')
    if isinstance(sections,dict) and sum(len(v) for v in sections.values() if isinstance(v,list))>2000: raise Invalid('Too many materials for one project')
    error=next(schema_validator(p['schema_version']).iter_errors(p),None)
    if error is not None: raise Invalid('Invalid project structure ('+str(error.validator)+')')
    if type(p['revision']) is not int or (p.get('lineage') and type(p['lineage']['revision']) is not int): raise Invalid('Revision must be integer')
    if not re.fullmatch(r'[0-9]{1,12}\.[0-9]{1,12}\.[0-9]{1,12}',p['rules_version']): raise Invalid('Invalid rules version')
    if p.get('lineage') and not re.fullmatch(r'[0-9a-f]{64}',p['lineage']['sha256']): raise Invalid('Invalid copy fingerprint')
    def nonblank(value):
        if not value.strip(): raise Invalid('Essential field empty')
    def valid_id(value):
        if not value.strip() or value != value.strip() or any(ord(c)<32 or ord(c)==127 or 0x80<=ord(c)<=0x9f for c in value): raise Invalid('Invalid identifier')
    valid_id(p['project_id']);nonblank(p['title']);nonblank(p['goal'])
    if p.get('lineage'): valid_id(p['lineage']['project_id'])
    for d in p['decisions']:
        valid_id(d['id']);nonblank(d['area']);nonblank(d['text'])
        for dep in d['depends_on']: valid_id(dep)
    nodes={d['id']:d for d in p['decisions']}
    if len(nodes)!=len(p['decisions']): raise Invalid('Duplicate rule ID')
    # Kahn: avoid recursion even with deep chains.
    degree={k:0 for k in nodes}; reverse={k:[] for k in nodes}
    for key,d in nodes.items():
        for dep in d['depends_on']:
            if dep not in nodes: raise Invalid('Missing dependency: '+dep)
            if d['status']=='DECISA' and nodes[dep]['status']!='DECISA': raise Invalid('Unapproved dependency: '+dep)
            degree[key]+=1;reverse[dep].append(key)
    queue=[k for k,n in degree.items() if not n]; count=0
    while queue:
        k=queue.pop();count+=1
        for other in reverse[k]:
            degree[other]-=1
            if degree[other]==0: queue.append(other)
    if count!=len(nodes): raise Invalid('Dependency cycle')
    if p['schema_version']=='0.2':
        for k in KEYS:
            for a in p['sections'][k]: valid_id(a['id']);nonblank(a['title'])
        ids=[a['id'] for k in KEYS for a in p['sections'][k]]
        if len(set(ids))!=len(ids): raise Invalid('Duplicate material ID')
    canonical(p)
    return p

def require_current(p):
    validate(p)
    if p['schema_version']!='0.2': raise Invalid('Explicit migration required')
    return p

def migrate(p):
    validate(p)
    if p['schema_version']!='0.1': raise Invalid('Migration available only from RC1')
    q=copy.deepcopy(p);q.update(schema_version='0.2',revision=p['revision']+1,sections={k:[] for k in KEYS},resume={'last_decision':None,'next_step':p['pending'][0] if p['pending'] else None,'warnings':['World, campaign, playtest, expansion and material data absent from RC1 schema: do not assume they do not exist.']},lineage={'project_id':p['project_id'],'revision':p['revision'],'sha256':digest(canonical(p)),'kind':'migration'})
    if p['mode']=='PLAY': q['resume']['warnings'].append('Trial state unavailable: do not resume game actions before reconstructing or agreeing state.')
    q['changelog'].append('RC1 → RC2 format migration; rules unchanged.')
    return validate(q)

def fork(p,title=None,new_id=None):
    require_current(p);q=copy.deepcopy(p)
    q['project_id']=new_id or str(uuid.uuid4())
    if q['project_id']==p['project_id']: raise Invalid('Copy requires new ID')
    q['title']=title or p['title']+' — variante';q['revision']=0;q['mode']='DESIGN'
    q['sections']['campaign']=[];q['sections']['playtest']=[]
    q['lineage']={'project_id':p['project_id'],'revision':p['revision'],'sha256':digest(canonical(p)),'kind':'fork'}
    q['resume']['warnings'].append('Design variant: previous campaign and trials not copied; rerun tests. Sheets, talents and expansions bound to original require explicit review.')
    q['changelog'].append('Design copy created; original unchanged.')
    return validate(q)

def compare(a,b):
    validate(a);validate(b)
    same=a['project_id']==b['project_id']; equal=canonical(a)==canonical(b)
    da={x['id']:x for x in a['decisions']};db={x['id']:x for x in b['decisions']}
    return {'same_project':same,'identical':equal,'revision_a':a['revision'],'revision_b':b['revision'],'added':sorted(db.keys()-da.keys()),'removed':sorted(da.keys()-db.keys()),'changed':sorted(k for k in da.keys()&db.keys() if da[k]!=db[k]),'other_changed':sorted(k for k in a.keys()|b.keys() if k!='decisions' and a.get(k)!=b.get(k)),'recommendation':'Mantieni entrambe le copie; nessuna fusione automatica.' if not equal else 'Le copie coincidono.'}

LEGACY_INTRO='''# Salvataggio privato del tuo GDR\n\nConserva questo file. Per continuare, caricalo in una nuova chat del Divertoscopio e scrivi «Riprendi il mio GDR».\nÈ una copia privata per l’autore: può contenere informazioni riservate. Non condividerla con i giocatori.\nNon modificare la sezione dati se vuoi mantenerne verificabile l’integrità.\n'''
INTRO='''# Private save of your TTRPG\n\nKeep this file. To continue, upload it in a new RoleVow chat and write “Resume my TTRPG”.\nThis is the author's private copy: it may contain confidential information. Do not share it with players.\nDo not edit the data section if you want to keep its integrity verifiable.\n'''
# Fixed header, JSON fenced block and checksum. JSON compact on one line: no embedded newline delimiters.
def make_md(p):
    require_current(p); raw=canonical(p)
    return (INTRO+'\nSHA256: '+digest(raw)+'\n\n```json\n').encode()+raw+b'\n```\n'

def read_md(raw):
    if len(raw)>MAX+4096: raise Invalid('File too large')
    prefix=next((x.encode()+b'\nSHA256: ' for x in (INTRO,LEGACY_INTRO) if raw.startswith(x.encode()+b'\nSHA256: ')),b'')
    if not prefix or not raw.endswith(b'\n```\n'): raise Invalid('Unrecognized Markdown save; use assisted recovery')
    header,sep,data=raw[len(prefix):-5].partition(b'\n\n```json\n')
    if not sep or not re.fullmatch(b'[0-9a-f]{64}',header) or digest(data).encode()!=header: raise Invalid('Save integrity not verified')
    return require_current(parse(data))

def make_zip(p):
    require_current(p);content={'PROGETTO.json':canonical(p),'LEGGIMI.txt':INTRO.encode()}
    manifest={'format':'DL-RC2','files':{k:{'bytes':len(v),'sha256':digest(v)} for k,v in content.items()}}
    content['MANIFEST.json']=canonical(manifest)
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(content.items()):
            info=zipfile.ZipInfo(k,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,v)
    return output.getvalue()

def read_zip(raw):
    if len(raw)>MAX+65536: raise Invalid('Archive too large')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=z.infolist();names=[i.filename for i in infos]
            if len(names)!=len(FILES) or set(names)!=FILES: raise Invalid('Unrecognized archive: extra, missing or duplicate files')
            if any(i.file_size>MAX or i.flag_bits&1 or i.is_dir() for i in infos) or sum(i.file_size for i in infos)>MAX+4096: raise Invalid('Unsupported or oversized archive')
            contents={}
            for i in infos:
                with z.open(i) as f: value=f.read(i.file_size+1)
                if len(value)!=i.file_size: raise Invalid('Inconsistent size')
                contents[i.filename]=value
    except Invalid: raise
    except (zipfile.BadZipFile,RuntimeError,NotImplementedError,EOFError,OSError,ValueError,zlib.error) as e: raise Invalid('Unreadable archive') from e
    m=parse(contents.pop('MANIFEST.json'))
    expected={'format':'DL-RC2','files':{k:{'bytes':len(v),'sha256':digest(v)} for k,v in contents.items()}}
    if canonical(m)!=canonical(expected): raise Invalid('Archive integrity not verified')
    return require_current(parse(contents['PROGETTO.json']))

def read(path):
    path=Path(path)
    raw=read_bounded(path,MAX+65536)
    if path.suffix.lower()=='.zip': return read_zip(raw)
    if path.suffix.lower()=='.md': return read_md(raw)
    if path.suffix.lower()=='.json': return validate(parse(raw))
    raise Invalid('Unsupported format')

def write_new(path,raw):
    # Atomic publication of a new file via hard link, never replace an existing path.
    path=Path(path); tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            tmp=Path(f.name);f.write(raw);f.flush();os.fsync(f.fileno())
        os.link(tmp,path)
    finally:
        if tmp is not None: tmp.unlink(missing_ok=True)

def export(p,path):
    path=Path(path);ext=path.suffix.lower()
    if ext=='.md': raw=make_md(p);check=read_md(raw)
    elif ext=='.zip': raw=make_zip(p);check=read_zip(raw)
    elif ext=='.json': raw=canonical(require_current(p));check=validate(parse(raw))
    else: raise Invalid('Choose a .md, .zip or .json file')
    if check!=p: raise Invalid('Round-trip verification failed')
    write_new(path,raw)
    if read(path)!=p or digest(read_bounded(path,MAX+65536))!=digest(raw): raise Invalid('Written file verification failed; retain copy for diagnosis')
    return digest(raw)

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='cmd',required=True)
    for name in ['check','export','migrate','fork','compare']:
        s=sub.add_parser(name);s.add_argument('source')
        if name in ['export','migrate','fork']: s.add_argument('destination')
        if name=='fork': s.add_argument('--title')
        if name=='compare': s.add_argument('other')
    args=parser.parse_args()
    try:
        p=read(args.source)
        if args.cmd=='check':
            print('Structure verified:',p['title']);print('Format:',p['schema_version'])
            print('Internal integrity verified' if Path(args.source).suffix.lower() in ('.md','.zip') else 'Plain JSON: structure verified, no source checksum')
        elif args.cmd=='compare': print(json.dumps(compare(p,read(args.other)),ensure_ascii=False,indent=2))
        else:
            if args.cmd=='migrate': p=migrate(p)
            if args.cmd=='fork': p=fork(p,args.title)
            print('SHA256:',export(p,args.destination))
    except (Invalid,OSError) as e: print('Operation not completed:',e,file=sys.stderr);return 1
    return 0
if __name__=='__main__': sys.exit(main())

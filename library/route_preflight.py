"""Offline post-gate scope checks; no automatic routing, no RNG, no mutation."""
from pathlib import Path
import hashlib, json
ROOT=Path(__file__).resolve().parents[1]
VARIANTS={'star-wars-ffg':('edge-of-the-empire','age-of-rebellion','force-and-destiny'), 'green-oaks-2022':('briscola','super-tombola'), 'fabula-ultima':('it-1.4','en-1.1'), 'ronin':('bare-bones','core-2024')}
SETTINGS={'eberron':('library/settings/EBERRON.md',{'dnd_2014':('2014',),'dnd_2024':('2024',)}),'journey-to-ragnarok':('library/settings/JOURNEY-TO-RAGNAROK.md',{'dnd_2014':('core-2018','quickstart-it-2017')}),'brancalonia':('adapters/brancalonia-5e2014/GASTROCOMICHE-CRAFT.md',{'brancalonia-5e2014':('2014',)})}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def read(root, rel, cap=2_000_000):
    p=root/rel
    if not p.is_relative_to(root) or p.resolve()!=p or not p.is_file() or p.stat().st_size>cap:raise ValueError('Unsafe or missing file')
    return p.read_bytes()
def registry(root):
    m=json.loads(read(root,'library/RUNTIME-MANIFEST.json'))
    if m.get('format')!='RV-RUNTIME-MANIFEST-1':raise ValueError('Incompatible manifest')
    for rel in ('SYSTEM-SUPPORT.md','SYSTEM-QUICKSTARTS.md','library/RULES-INDEX.json'):
        raw=read(root,rel)
        if m['git_blobs'].get(rel)!=blob(raw) or m['sha256'].get(rel)!=sha(raw):raise ValueError('Registry integrity mismatch')
    j=json.loads(read(root,'library/RULES-INDEX.json'))
    if j.get('format')!='RV-RULES-INDEX-1':raise ValueError('Incompatible index')
    rows={r['id']:r for r in j['profiles']}
    if len(rows)!=77 or len(j['profiles'])!=77:raise ValueError('Invalid route inventory')
    return j,rows

def verified(root,r):
    import re
    p=r['path']; q=r['quickstart']; mode=r['entry_mode']
    if not re.fullmatch(r'adapters/[a-z0-9-]+/ADAPTER\.md',p):raise ValueError('Invalid adapter path')
    a=read(root,p)
    if blob(a)!=r['git_blob'] or sha(a)!=r['sha256']:raise ValueError('Adapter hash mismatch')
    qp=str(Path(p).with_name('QUICKSTART.md'))
    if q['path']!=qp or q['mode']!=mode or q['sha256']!=sha(read(root,qp)):raise ValueError('Quickstart mismatch')
    support=read(root,'SYSTEM-SUPPORT.md').decode('utf-8')
    expected=f"| {r['id']} | {r['edition']} | {r['mode']} | {mode} | [ADAPTER.md]({p}) |"
    if support.splitlines().count(expected)!=1:raise ValueError('Canonical support row mismatch')
    qs=read(root,'SYSTEM-QUICKSTARTS.md').decode('utf-8')
    matching=[l for l in qs.splitlines() if f']({qp})' in l and l.startswith('|')]
    if len(matching)!=1 or not matching[0].endswith(f'| {mode} |'):raise ValueError('Canonical quickstart row mismatch')

def flags(*values):
    if any(type(x) is not bool for x in values):raise ValueError('Invalid confirmation flag')
def check_route(profile,*,edition,requested_mode,gate_passed=False,scope_confirmed=False,conditions_confirmed=False,noncommercial_confirmed=False,variant=None,host_profile=None,root=ROOT):
    flags(gate_passed,scope_confirmed,conditions_confirmed,noncommercial_confirmed)
    if requested_mode not in ('play','assist'):raise ValueError('Invalid requested mode')
    out={'profile':profile,'mode':requested_mode,'status':'REVIEW_REQUIRED','reason':'gate_or_scope'}
    if not gate_passed or not scope_confirmed:return out
    root=Path(root).resolve(); _,rows=registry(root)
    if type(profile) is not str or profile not in rows:return dict(out,reason='profile')
    r=rows[profile];verified(root,r)
    if edition!=r['edition']:return dict(out,reason='edition')
    if r['mode']=='NC_SA' and not noncommercial_confirmed:return dict(out,reason='noncommercial')
    if r['entry_mode']=='assist' and requested_mode=='play':return dict(out,status='STOP',reason='assisted_only')
    if (r['entry_mode'] in ('assist','conditional') or requested_mode=='assist') and not conditions_confirmed:return dict(out,reason='conditions')
    if profile in VARIANTS:
        if type(variant) is not str or variant not in VARIANTS[profile]:return dict(out,reason='variant')
        out['variant']=variant
    elif variant is not None:return dict(out,reason='unexpected_variant')
    if profile=='mythic-gme-2e':
        if type(host_profile) is not str or host_profile==profile or host_profile not in rows:return dict(out,reason='host')
        out['host_profile']=host_profile
    elif host_profile is not None:return dict(out,reason='unexpected_host')
    return dict(out,status='CONSISTENT',reason='declared_scope_only')

def review_setting(setting,*,profile,edition,version,intent,gate_passed=False,scope_confirmed=False,root=ROOT):
    flags(gate_passed,scope_confirmed)
    if intent not in ('play','prepare','reference','ordinary'):raise ValueError('Invalid intent')
    out={'status':'NO_LOAD','reason':'gate_or_intent','route_selected':False,'applied':False}
    if not gate_passed or not scope_confirmed or intent not in ('play','prepare'):return out
    if type(setting) is not str or setting not in SETTINGS:return dict(out,status='REVIEW_REQUIRED',reason='setting')
    rel,bases=SETTINGS[setting]
    if type(profile) is not str or profile not in bases:return dict(out,status='REVIEW_REQUIRED',reason='base')
    if type(version) is not str or version not in bases[profile]:return dict(out,status='REVIEW_REQUIRED',reason='version')
    root=Path(root).resolve(); j,rows=registry(root); r=rows[profile];verified(root,r)
    if edition!=r['edition']:return dict(out,status='REVIEW_REQUIRED',reason='edition')
    item=j.get('setting_guides',{}).get(setting)
    if not item or item['path']!=rel or item['sha256']!=sha(read(root,rel)):raise ValueError('Setting guide mismatch')
    return dict(out,status='FOUND',reason='declared_scope_only',path=rel,profile=profile,edition=edition,version=version)

def _scoped_profile(profile, expected_edition, gate_passed, scope_confirmed, root):
    flags(gate_passed,scope_confirmed)
    if not gate_passed or not scope_confirmed:raise ValueError('Gate and scope required')
    root=Path(root).resolve();_,rows=registry(root)
    if type(profile) is not str or profile not in rows:raise ValueError('Unknown profile')
    r=rows[profile]
    if r['edition']!=expected_edition:raise ValueError('Edition mismatch')
    verified(root,r)
    return root,r

def lookup_bibliography(profile,*,trigger,expected_edition,gate_passed=False,scope_confirmed=False,root=ROOT):
    """Explicit deep dive or claim only. Validate local metadata, return no bibliography content."""
    if trigger not in ('deep_dive','claim'):raise ValueError('Bibliography not requested')
    root,r=_scoped_profile(profile,expected_edition,gate_passed,scope_confirmed,root)
    item=r.get('bibliography');out={'profile':profile,'edition':r['edition'],'status':'NOT_AVAILABLE','external_access':False,'content_returned':False}
    if item is None:return out
    expected=str(Path(r['path']).with_name('REFERENCES.md'))
    if set(item)!={'path','sha256','scope'} or item['path']!=expected or item['scope']!='identification_and_requested_reading_only' or sha(read(root,expected,100_000))!=item['sha256']:raise ValueError('Bibliography mismatch')
    return dict(out,status='FOUND',bibliography=dict(item))

def _calculator(root,item,base,generic=False):
    rel=str(base/'calculator.py');notice=str(base/'LICENSE-NOTICE.md');keys={'path','sha256','notice','notice_sha256'}|({'scope'} if generic else set())
    if not isinstance(item,dict) or set(item)!=keys or item['path']!=rel or item['notice']!=notice or (generic and item['scope']!='generic_only'):raise ValueError('Calculator metadata mismatch')
    if sha(read(root,rel,100_000))!=item['sha256'] or sha(read(root,notice,100_000))!=item['notice_sha256']:raise ValueError('Calculator or notice mismatch')
    return dict(item)

def lookup_calculator(profile,*,expected_edition,gate_passed=False,scope_confirmed=False,root=ROOT):
    """Metadata only; never execute code, generate a roll or apply state changes."""
    root,r=_scoped_profile(profile,expected_edition,gate_passed,scope_confirmed,root)
    out={'profile':profile,'edition':r['edition'],'status':'NOT_AVAILABLE','applied':False,'roll_generated':False}
    item=r.get('calculator')
    if item is None:return out
    return dict(out,status='FOUND',calculator=_calculator(root,item,Path(r['path']).parent/'math'))

def lookup_generic_calculator(tool,*,gate_passed=False,scope_confirmed=False,root=ROOT):
    flags(gate_passed,scope_confirmed)
    if tool not in ('gumshoe-one-2-one','partition-tools') or not gate_passed or not scope_confirmed:raise ValueError('Explicit generic tool and scope required')
    root=Path(root).resolve(); j,_=registry(root);item=j.get('generic_calculators',{}).get(tool)
    return {'status':'FOUND','tool':tool,'calculator':_calculator(root,item,Path('library/calculators')/tool,True),'applied':False,'roll_generated':False,'route_selected':False}

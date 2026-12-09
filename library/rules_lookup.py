"""Offline index verification and scoped heading retrieval. No network or rules inference."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]

def _index(root):
    p=root/'library/RULES-INDEX.json';data=json.loads(p.read_text(encoding='utf-8'))
    if data.get('format')!='RV-RULES-INDEX-1' or not isinstance(data.get('profiles'),list):raise ValueError('Incompatible index')
    entries={}
    for r in data['profiles']:
        k=r['id'];path=r['path']
        if not isinstance(k,str) or k in entries or not isinstance(path,str) or not re.fullmatch(r'adapters/[a-z0-9-]+/ADAPTER\.md',path):raise ValueError('Invalid route')
        entries[k]=r
    return entries

def lookup(profile,heading=None,*,root=ROOT,scope_confirmed=False,noncommercial_confirmed=False):
    """Return verified metadata and optionally one matching Markdown section (not external manuals)."""
    root=Path(root).resolve();rows=_index(root)
    if type(profile) is not str or profile not in rows:raise ValueError('Unknown profile; no automatic fallback')
    r=rows[profile];path=(root/r['path']).resolve()
    if not path.is_relative_to(root/'adapters'):raise ValueError('Path outside repository')
    raw=path.read_bytes()
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()!=r['git_blob']:raise ValueError('Inconsistent hash; do not use a different adapter revision')
    result={'profile':profile,'edition':r['edition'],'mode':r['mode'],'path':r['path'],'sha256':hashlib.sha256(raw).hexdigest(),'git_blob':r['git_blob'],'entry_mode':r['entry_mode'],'source_metadata':r.get('source_metadata'),'scope':'Local adapter only; no RAW or licence certification.'}
    if heading is None:return result
    if scope_confirmed is not True:raise ValueError("Confirm source and mode scope before retrieval")
    if r['mode']=='NC_SA' and noncommercial_confirmed is not True:raise ValueError("NC module: confirm authorized noncommercial use")
    if not isinstance(heading,str) or not heading.strip() or len(heading)>160:raise ValueError('Invalid heading')
    lines=raw.decode('utf-8').splitlines();heads=[];fenced=False
    for i,line in enumerate(lines):
        if line.lstrip().startswith('```') or line.lstrip().startswith('~~~'):fenced=not fenced;continue
        if fenced:continue
        m=re.match(r'^(#{1,6})\s+(.+?)\s*#*\s*$',line)
        if m:heads.append((i,len(m[1]),m[2].strip()))
    term=heading.strip().casefold();matches=[h for h in heads if term in h[2].casefold()];exact=[h for h in matches if h[2].casefold()==term];matches=exact or matches
    if len(matches)!=1:return {**result,'status':'AMBIGUOUS' if matches else 'NOT_FOUND','headings':[h[2] for h in matches[:20]],'count':len(matches)}
    start,level,title=matches[0];end=next((i for i,l,_ in heads if i>start and l<=level),len(lines));content='\n'.join(lines[start:end]);
    if len(content)>12000:return {**result,'status':'SECTION_TOO_LARGE','heading':title,'lines':[start+1,end]}
    return {**result,'status':'FOUND','heading':title,'lines':[start+1,end],'content':content}

"""RC7: reviewed, recipient-specific text kits; never exports a private project automatically."""
import argparse, copy, io as stream, json, sys, zipfile
from pathlib import Path
import project_io as pio
import creative_tools as creative

# Fixed output names: no user-supplied paths, archive extraction, macros or HTML.
SLOTS={'quickstart':'01-Quick-rules.txt','player_manual':'02-Player-manual.txt','sheet':'03-Sheets.txt','adventure':'04-Intro-adventure.txt','reference':'05-Quick-reference.txt','feedback':'06-Feedback.txt','credits':'07-Sources-and-credits.txt','master_manual':'08-GM-guide-CONFIDENTIAL.txt','master_adventure':'09-GM-adventure-CONFIDENTIAL.txt'}
PRIVATE={'master_manual','master_adventure'}
MAX_TEXT=100_000

def need(ok,msg):
    if not ok: raise pio.Invalid(msg)

def shape(x,keys): need(isinstance(x,dict) and set(x)==set(keys),'Missing or unknown fields')
def clean(x,*,allow_blank=False):
    need(isinstance(x,str) and (allow_blank or bool(x.strip())) and len(x)<=MAX_TEXT,'Missing or oversized text')
    need(all(c in '\n\t' or (ord(c)>=32 and ord(c)!=127 and not 0x80<=ord(c)<=0x9f and not 0x202a<=ord(c)<=0x202e and not 0x2066<=ord(c)<=0x2069 and ord(c) not in (0x061c,0x200e,0x200f,0x2028,0x2029,0x2060,0xfeff) and not 0xd800<=ord(c)<=0xdfff) for c in x),'Control characters not allowed')
    return x

def unique_list(x):
    need(isinstance(x,list) and len(x)<=200 and all(isinstance(v,str) and v for v in x),'Invalid selection')
    need(len(x)==len(set(x)),'Duplicate selection')

def preview(p, selection):
    pio.require_current(p)
    shape(selection,{'audience','title','rules','sheets','drafts'})
    audience=selection['audience']; need(audience in ('players','master'),'Invalid audience')
    title=clean(selection['title']); need('\n' not in title and '\t' not in title,'Title must be one line'); unique_list(selection['rules'])
    rules={x['id']:x for x in p['decisions']}
    chosen=set(selection['rules']); blocks={}
    def add(slot,body): blocks.setdefault(slot,[]).append(clean(body))
    for key in selection['rules']:
        need(key in rules and rules[key]['status']=='DECISA','Only selected approved rules can be exported')
        need(set(rules[key]['depends_on'])<=chosen,'Select required rules as well')
        add('quickstart',rules[key]['text'])
    need(isinstance(selection['sheets'],list) and len(selection['sheets'])<=100,'Invalid sheet selection')
    materials=creative.stored(p) if selection['sheets'] else {}; seen=set()
    for row in selection['sheets']:
        shape(row,{'id','fields','title'}); key=row['id'];need(isinstance(key,str) and key not in seen,'Duplicate or invalid sheet');seen.add(key)
        unique_list(row['fields']); need(bool(row['fields']),'Select at least one field')
        m=materials.get(key);need(m is not None and m['kind']=='sheet','Sheet unavailable')
        need(all(m[k]==v for k,v in creative.binding(p).items()),'Sheet needs review after rule change')
        fields={f['id']:f for f in m['fields']}; lines=[clean(row['title'])]; need('\n' not in lines[0] and '\t' not in lines[0],'Sheet title must be one line')
        for fid in row['fields']:
            need(fid in fields,'Field unavailable'); f=fields[fid]
            need(audience=='master' or not f['private'],'Private field excluded from player kit')
            value=f['value']; value=('Yes' if value else 'No') if type(value) is bool else str(value)
            # No private identifiers, unselected values or raw sheet object.
            value=clean(value,allow_blank=True)
            lines.append(clean(f['label'])+': '+(value if value.strip() else 'To be defined'))
        add('sheet','\n'.join(lines))
    need(isinstance(selection['drafts'],list) and len(selection['drafts'])<=100,'Invalid materials')
    for draft in selection['drafts']:
        shape(draft,{'slot','text'}); slot=draft['slot']
        need(isinstance(slot,str) and slot in SLOTS,'Unsupported material type')
        need(audience=='master' or slot not in PRIVATE,'Private material requires separate GM kit')
        add(slot,draft['text'])
    need(bool(blocks),'No content selected')
    heading=('PLAYER KIT' if audience=='players' else 'GM KIT — CONFIDENTIAL')+'\n'+title+'\nRules version: '+p['rules_version']+'\n'
    files={'00-Readme.txt':heading+'\nSelected materials for this trial. Not a project save.\n'+('Share only after author review.' if audience=='players' else 'Do not forward to players.')+'\n'}
    for slot,parts in blocks.items(): files[SLOTS[slot]]=heading+'\n'+'\n\n'.join(parts)+'\n'
    need(sum(len(v.encode('utf-8')) for v in files.values())<=pio.MAX,'Kit too large: select fewer materials')
    # The reviewed preview contains EXACT delivered texts, not a promise of semantic privacy.
    result={'audience':audience,'project_sha256':pio.digest(pio.canonical(p)),'selection':copy.deepcopy(selection),'files':files}
    result['review_sha256']=pio.digest(pio.canonical(result))
    return result

def make(p,review,approved_digest):
    need(isinstance(review,dict) and 'selection' in review,'Missing preview')
    expected=preview(p,review['selection'])
    need(pio.canonical(review)==pio.canonical(expected),'Stale or altered preview: repeat review')
    need(isinstance(approved_digest,str) and approved_digest==expected['review_sha256'],'Explicit approval of preview and audience required')
    output=stream.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,value in sorted(expected['files'].items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,value.encode('utf-8'))
    raw=output.getvalue()
    with zipfile.ZipFile(stream.BytesIO(raw)) as z:
        need(z.testzip() is None and set(z.namelist())==set(expected['files']) and all(z.read(n)==v.encode() for n,v in expected['files'].items()),'Kit verification failed')
    return raw

def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='cmd',required=True)
    for cmd in ('preview','export'):
        s=sub.add_parser(cmd);s.add_argument('project');s.add_argument('input');s.add_argument('output')
        if cmd=='export':s.add_argument('--approved-digest',required=True)
    args=a.parse_args()
    try:
        p=pio.read(args.project); 
        obj=pio.parse_file(args.input)
        out=Path(args.output)
        if args.cmd=='preview': raw=pio.canonical(preview(p,obj))
        else:
            need(out.suffix.lower()=='.zip','Kit requires a ZIP archive');raw=make(p,obj,args.approved_digest)
        pio.write_new(out,raw);need(out.read_bytes()==raw,'Written file not verified')
        print('File verified:',out.name,'SHA256:',pio.digest(raw));return 0
    except (pio.Invalid,OSError,TypeError,KeyError) as e:print('Operation not completed:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

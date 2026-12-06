"""RC7: reviewed, recipient-specific text kits; never exports a private project automatically."""
import argparse, copy, io as stream, json, sys, zipfile
from pathlib import Path
import project_io as pio
import creative_tools as creative

# Fixed output names: no user-supplied paths, archive extraction, macros or HTML.
SLOTS={'quickstart':'01-Regole-rapide.txt','player_manual':'02-Manuale-giocatore.txt','sheet':'03-Schede.txt','adventure':'04-Avventura-introduttiva.txt','reference':'05-Riferimenti-rapidi.txt','feedback':'06-Feedback.txt','credits':'07-Fonti-e-crediti.txt','master_manual':'08-Guida-Master-RISERVATA.txt','master_adventure':'09-Avventura-Master-RISERVATA.txt'}
PRIVATE={'master_manual','master_adventure'}
MAX_TEXT=100_000

def need(ok,msg):
    if not ok: raise pio.Invalid(msg)

def shape(x,keys): need(isinstance(x,dict) and set(x)==set(keys),'Campi mancanti o non riconosciuti')
def clean(x,*,allow_blank=False):
    need(isinstance(x,str) and (allow_blank or bool(x.strip())) and len(x)<=MAX_TEXT,'Testo mancante o troppo lungo')
    need(all(c in '\n\t' or (ord(c)>=32 and ord(c)!=127 and not 0x80<=ord(c)<=0x9f and not 0x202a<=ord(c)<=0x202e and not 0x2066<=ord(c)<=0x2069 and ord(c) not in (0x061c,0x200e,0x200f,0x2028,0x2029,0x2060,0xfeff) and not 0xd800<=ord(c)<=0xdfff) for c in x),'Caratteri di controllo non consentiti')
    return x

def unique_list(x):
    need(isinstance(x,list) and len(x)<=200 and all(isinstance(v,str) and v for v in x),'Selezione non valida')
    need(len(x)==len(set(x)),'Selezione duplicata')

def preview(p, selection):
    pio.require_current(p)
    shape(selection,{'audience','title','rules','sheets','drafts'})
    audience=selection['audience']; need(audience in ('players','master'),'Destinatario non valido')
    title=clean(selection['title']); need('\n' not in title and '\t' not in title,'Titolo su una sola riga'); unique_list(selection['rules'])
    rules={x['id']:x for x in p['decisions']}
    chosen=set(selection['rules']); blocks={}
    def add(slot,body): blocks.setdefault(slot,[]).append(clean(body))
    for key in selection['rules']:
        need(key in rules and rules[key]['status']=='DECISA','Sono esportabili solo regole approvate e selezionate')
        need(set(rules[key]['depends_on'])<=chosen,'Selezionare anche le regole necessarie')
        add('quickstart',rules[key]['text'])
    need(isinstance(selection['sheets'],list) and len(selection['sheets'])<=100,'Selezione schede non valida')
    materials=creative.stored(p) if selection['sheets'] else {}; seen=set()
    for row in selection['sheets']:
        shape(row,{'id','fields','title'}); key=row['id'];need(isinstance(key,str) and key not in seen,'Scheda duplicata o non valida');seen.add(key)
        unique_list(row['fields']); need(bool(row['fields']),'Seleziona almeno un campo')
        m=materials.get(key);need(m is not None and m['kind']=='sheet','Scheda non disponibile')
        need(all(m[k]==v for k,v in creative.binding(p).items()),'Scheda da rivalutare dopo cambio delle regole')
        fields={f['id']:f for f in m['fields']}; lines=[clean(row['title'])]; need('\n' not in lines[0] and '\t' not in lines[0],'Titolo della scheda su una sola riga')
        for fid in row['fields']:
            need(fid in fields,'Campo non disponibile'); f=fields[fid]
            need(audience=='master' or not f['private'],'Campo riservato: escluso dal kit giocatori')
            value=f['value']; value=('Sì' if value else 'No') if type(value) is bool else str(value)
            # No private identifiers, unselected values or raw sheet object.
            value=clean(value,allow_blank=True)
            lines.append(clean(f['label'])+': '+(value if value.strip() else 'Da definire'))
        add('sheet','\n'.join(lines))
    need(isinstance(selection['drafts'],list) and len(selection['drafts'])<=100,'Materiali non validi')
    for draft in selection['drafts']:
        shape(draft,{'slot','text'}); slot=draft['slot']
        need(isinstance(slot,str) and slot in SLOTS,'Tipo di materiale non supportato')
        need(audience=='master' or slot not in PRIVATE,'Materiale riservato: serve un kit Master separato')
        add(slot,draft['text'])
    need(bool(blocks),'Nessun contenuto selezionato')
    heading=('KIT PER I GIOCATORI' if audience=='players' else 'KIT MASTER — RISERVATO')+'\n'+title+'\nVersione delle regole: '+p['rules_version']+'\n'
    files={'00-Leggimi.txt':heading+'\nMateriali selezionati per questa prova. Non è un salvataggio del progetto.\n'+('Da condividere solo dopo controllo dell’autore.' if audience=='players' else 'Non inoltrare ai giocatori.')+'\n'}
    for slot,parts in blocks.items(): files[SLOTS[slot]]=heading+'\n'+'\n\n'.join(parts)+'\n'
    need(sum(len(v.encode('utf-8')) for v in files.values())<=pio.MAX,'Kit troppo grande: seleziona meno materiali')
    # The reviewed preview contains EXACT delivered texts, not a promise of semantic privacy.
    result={'audience':audience,'project_sha256':pio.digest(pio.canonical(p)),'selection':copy.deepcopy(selection),'files':files}
    result['review_sha256']=pio.digest(pio.canonical(result))
    return result

def make(p,review,approved_digest):
    need(isinstance(review,dict) and 'selection' in review,'Anteprima mancante')
    expected=preview(p,review['selection'])
    need(pio.canonical(review)==pio.canonical(expected),'Anteprima obsoleta o alterata: ripetere il controllo')
    need(isinstance(approved_digest,str) and approved_digest==expected['review_sha256'],'Serve approvazione esplicita di questa anteprima e del destinatario')
    output=stream.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,value in sorted(expected['files'].items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,value.encode('utf-8'))
    raw=output.getvalue()
    with zipfile.ZipFile(stream.BytesIO(raw)) as z:
        need(z.testzip() is None and set(z.namelist())==set(expected['files']) and all(z.read(n)==v.encode() for n,v in expected['files'].items()),'Verifica del kit fallita')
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
            need(out.suffix.lower()=='.zip','Il kit richiede un archivio ZIP');raw=make(p,obj,args.approved_digest)
        pio.write_new(out,raw);need(out.read_bytes()==raw,'File scritto non verificato')
        print('File verificato:',out.name,'SHA256:',pio.digest(raw));return 0
    except (pio.Invalid,OSError,TypeError,KeyError) as e:print('Operazione non completata:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

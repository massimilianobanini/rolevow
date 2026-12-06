"""RC6: bounded, private design materials. No execution of imported content."""
import argparse, copy, json, re, sys
from pathlib import Path
import project_io as io
PREFIX='dl6:'
KINDS={'sheet':'materials','talents':'materials','expansion':'expansions'}
def need(ok,msg):
    if not ok: raise io.Invalid(msg)
def shape(x, keys): need(isinstance(x,dict) and set(x)==set(keys),'Campi non riconosciuti o mancanti')
def string(x): return isinstance(x,str) and bool(x.strip()) and len(x)<=500

def ident(x): return isinstance(x,str) and re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',x) is not None

def unique(items):
    need(isinstance(items,list) and len(items)<=200 and all(ident(x) for x in items),'Elenco identificativi non valido')
    need(len(set(items))==len(items),'Identificativo duplicato')

def graph(nodes):
    need(isinstance(nodes,list) and 0<len(nodes)<=200,'Numero di elementi non supportato')
    for n in nodes:
        shape(n,{'id','title','requires','description'});need(ident(n['id']) and string(n['title']) and string(n['description']),'Elemento non valido');unique(n['requires'])
    ids=[n['id'] for n in nodes];unique(ids); done=set(); waiting={n['id']:set(n['requires']) for n in nodes}
    need(all(v<=set(ids) for v in waiting.values()),'Prerequisito mancante')
    while waiting:
        ready={k for k,v in waiting.items() if v<=done};need(bool(ready),'Ciclo nei prerequisiti')
        done|=ready
        for k in ready: del waiting[k]
    return nodes

def validate_material(m):
    need(isinstance(m,dict) and isinstance(m.get('kind'),str) and m['kind'] in KINDS,'Tipo non supportato')
    base={'kind','id','title','project_id','rules_version','base_hash'}
    kind=m['kind']; shape(m,base|({'fields'} if kind=='sheet' else {'nodes'} if kind=='talents' else {'requires','description','proposals'}))
    need(ident(m['id']) and string(m['title']) and string(m['project_id']) and isinstance(m['rules_version'],str) and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',m['rules_version']) and isinstance(m['base_hash'],str) and re.fullmatch(r'[0-9a-f]{64}',m['base_hash']),'Identità del materiale non valida')
    if kind=='sheet':
        fields=m['fields'];need(isinstance(fields,list) and 0<len(fields)<=100,'Numero di campi non supportato')
        for f in fields:
            shape(f,{'id','label','type','value','private'})
            need(ident(f['id']) and string(f['label']) and type(f['private']) is bool,'Campo non valido')
            v=f['value'];t=f['type'];need(isinstance(t,str) and ((t=='text' and isinstance(v,str) and len(v)<=5000) or (t=='integer' and type(v)is int and abs(v)<=10**9) or (t=='boolean' and type(v)is bool)),'Valore incompatibile con il campo')
        unique([f['id'] for f in fields])
    elif kind=='talents': graph(m['nodes'])
    else:
        unique(m['requires']);need(string(m['description']),'Descrizione mancante')
        need(isinstance(m['proposals'],list) and 0<len(m['proposals'])<=100 and all(string(x) for x in m['proposals']),'Proposte non valide')
    return m

def binding(p):
    io.require_current(p)
    # Bind to approved rules AND formal procedures, not unrelated campaign state.
    return {'project_id':p['project_id'],'rules_version':p['rules_version'],'base_hash':io.digest(io.canonical({'decisions':[x for x in p['decisions'] if x['status']=='DECISA'],'formal':[x for x in p['sections']['materials'] if x['id'].startswith('dl-rule') or x['id']=='__dl_rule_engine__']}))}

def stored(p):
    found={}
    for section in set(KINDS.values()):
        for row in p['sections'][section]:
            if not row['id'].startswith(PREFIX): continue
            m=validate_material(io.parse(row['content'].encode()))
            need(row['id']==PREFIX+m['id'] and row['title']==m['title'] and KINDS[m['kind']]==section,'Materiale incoerente')
            need(m['id'] not in found,'Materiale duplicato');found[m['id']]=m
    return found

def check(p,m):
    io.require_current(p);validate_material(m);current=binding(p);need(all(m[k]==v for k,v in current.items()),'Materiale associato a un altro progetto o a regole cambiate')
    items=stored(p);need(m['id'] not in items,'Esiste già un materiale con questo nome interno; crea una copia')
    if m['kind']=='expansion':
        for dep in m['requires']:
            need(dep in items and items[dep]['kind']=='expansion','Espansione richiesta mancante')
            need(all(items[dep][k]==v for k,v in current.items()),'Espansione richiesta da rivalutare')
        # Validate all reachable dependency chains, including stale or corrupt imported content.
        todo=list(m['requires']);seen=set()
        while todo:
            d=todo.pop()
            if d in seen: continue
            seen.add(d);item=items.get(d)
            need(item is not None and item['kind']=='expansion' and all(item[k]==v for k,v in current.items()),'Dipendenza indiretta mancante o da rivalutare')
            todo.extend(item['requires'])
        graph([{'id':k,'title':items[k]['title'],'description':items[k]['description'],'requires':items[k]['requires']} for k in seen]+[{'id':m['id'],'title':m['title'],'description':m['description'],'requires':m['requires']}])
    return {'title':m['title'],'kind':m['kind'],'status':'proposta privata, non attiva','base_unchanged':True,'requires':m.get('requires',[])}

def add(p,m,approved=False):
    need(approved is True,'Serve il consenso al salvataggio della proposta');need(p.get('mode') in ('DESIGN','PATCH'),'Non modificare il progetto durante la prova')
    check(p,m);q=copy.deepcopy(p);q['sections'][KINDS[m['kind']]].append({'id':PREFIX+m['id'],'title':m['title'],'content':io.canonical(m).decode()});q['revision']+=1;q['changelog'].append('Materiale privato salvato: '+m['title']+'; regole base invariate.')
    return io.require_current(q)

def eligible(m,owned):
    validate_material(m);need(m['kind']=='talents','Serve un albero di talenti');unique(owned);nodes={n['id']:n for n in m['nodes']};s=set(owned);need(s<=set(nodes),'Talento sconosciuto');need(all(set(nodes[k]['requires'])<=s for k in s),'Prerequisiti non rispettati')
    return [n['id'] for n in m['nodes'] if n['id'] not in s and set(n['requires'])<=s]

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('project');a.add_argument('material');a.add_argument('--save');a.add_argument('--approved',action='store_true');args=a.parse_args()
    try:
        p=io.read(args.project);m=io.parse_file(args.material);report=check(p,m)
        if args.save: report['sha256']=io.export(add(p,m,args.approved),args.save)
        print(json.dumps(report,ensure_ascii=False,indent=2));return 0
    except (io.Invalid,OSError) as e: print('Operazione non completata:',e,file=sys.stderr);return 1
if __name__=='__main__': sys.exit(main())

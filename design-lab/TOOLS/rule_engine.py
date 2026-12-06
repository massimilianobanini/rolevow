"""RC3 bounded, deterministic rule interpreter. No eval, external execution or RNG.
The caller is responsible for authentic author consent and ownership of inputs.
"""
import copy, re, sys, json, argparse
from pathlib import Path
import project_io as io

Invalid=io.Invalid
LIMIT=10**9
MAX_EVENTS=256
MAX_FORMULA_NODES=32768
ID=re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}\Z')
MATERIAL='dl-rule-engine-v1'
OPS={'add','sub','mul','floor_div','min','max','lt','le','eq','ge','gt','and','or','not'}

def need(ok,msg):
    if not ok: raise Invalid(msg)
def shape(x,keys):
    need(type(x) is dict and set(x)==set(keys),'Campi non validi')
def integer(x):
    need(type(x) is int and -LIMIT<=x<=LIMIT,'Intero fuori limite o non valido');return x
def ident(x):
    need(type(x) is str and ID.fullmatch(x) is not None,'Identificativo non valido');return x
def mapping(x,n=64):
    need(type(x) is dict and len(x)<=n,'Mappa troppo grande o non valida')
    for k in x: ident(k)
    return x
def seq(x,n=32):
    need(type(x) is list and len(x)<=n,'Lista troppo grande o non valida');return x
def bounds(x,initial=False):
    shape(x,{'min','max','initial'} if initial else {'min','max'})
    a,b=integer(x['min']),integer(x['max']);need(a<=b,'Intervallo invertito')
    if initial: need(a<=integer(x['initial'])<=b,'Valore iniziale fuori intervallo')
def bounded(x,b):
    integer(x);need(b['min']<=x<=b['max'],'Risorsa o input fuori intervallo');return x

def approved(project):
    io.require_current(project)
    return {d['id']:d for d in project['decisions'] if d['status']=='DECISA'}
def decision_hash(project):
    return io.digest(io.canonical(approved(project)))
def fingerprint(spec): return io.digest(io.canonical(spec))

def expression(x,refs,depth=0,budget=None):
    if budget is None: budget=[256]
    budget[0]-=1;need(depth<=12 and budget[0]>=0,'Formula troppo complessa')
    if type(x) is int: integer(x);return
    need(type(x) is dict,'Formula non valida')
    if set(x)=={'ref'}:
        need(type(x['ref']) is str and x['ref'] in refs,'Riferimento non disponibile');return
    shape(x,{'op','args'});op=x['op'];need(type(op) is str and op in OPS,'Operazione non supportata')
    a=seq(x['args'],2);need(len(a)==(1 if op=='not' else 2),'Numero di argomenti non valido')
    for q in a: expression(q,refs,depth+1,budget)

def formula_nodes(x):
    if type(x) is int or 'ref' in x:return 1
    return 1+sum(formula_nodes(a) for a in x['args'])

def evaluate(x,env):
    if type(x) is int: return x
    if 'ref' in x: return env[x['ref']]
    op=x['op'];a=[evaluate(q,env) for q in x['args']];u=a[0];v=a[-1]
    if op=='floor_div': need(v!=0,'Divisione per zero');r=u//v
    elif op=='add':r=u+v
    elif op=='sub':r=u-v
    elif op=='mul':r=u*v
    elif op=='min':r=min(u,v)
    elif op=='max':r=max(u,v)
    elif op=='lt':r=int(u<v)
    elif op=='le':r=int(u<=v)
    elif op=='eq':r=int(u==v)
    elif op=='ge':r=int(u>=v)
    elif op=='gt':r=int(u>v)
    else:
        need(all(z in (0,1) for z in a),'Condizione non booleana')
        r=int(not u) if op=='not' else int(bool(u) and bool(v)) if op=='and' else int(bool(u) or bool(v))
    return integer(r)

def validate_spec(project,spec):
    rules=approved(project);shape(spec,{'format','approved_sha256','fields','derived','actions'})
    need(spec['format']=='DL-RULES-1' and spec['approved_sha256']==decision_hash(project),'Regole approvate cambiate: nuova formalizzazione necessaria')
    fields=mapping(spec['fields']);refs={'state.'+k for k in fields}
    for x in fields.values(): bounds(x,True)
    # Ordered list defines dependency order. Forward/circular refs are rejected.
    derived=seq(spec['derived'],64);seen=set()
    for d in derived:
        shape(d,{'id','expr','rule'});k=ident(d['id']);need(k not in seen,'Valore derivato duplicato');seen.add(k)
        need(type(d['rule']) is str and d['rule'] in rules,'Regola derivata non approvata');expression(d['expr'],refs);refs.add('derived.'+k)
    for name,a in mapping(spec['actions']).items():
        shape(a,{'rule','inputs','guards','effects'});need(type(a['rule']) is str and a['rule'] in rules,'Azione non approvata')
        inputs=mapping(a['inputs'],16)
        for b in inputs.values():bounds(b)
        local=refs|{'input.'+k for k in inputs}
        for g in seq(a['guards'],16): expression(g,local)
        targets=set()
        for e in seq(a['effects'],32):
            shape(e,{'field','expr'});k=e['field'];need(type(k) is str and k in fields and k not in targets,'Campo effetto non valido o duplicato');targets.add(k);expression(e['expr'],local)
    need(sum(formula_nodes(d['expr']) for d in derived)+sum(sum(formula_nodes(g) for g in a['guards'])+sum(formula_nodes(e['expr']) for e in a['effects']) for a in spec['actions'].values())<=MAX_FORMULA_NODES,'Motore troppo complesso: suddividi le procedure')
    io.canonical(spec);return spec

def install(project,spec,*,consent=False):
    need(consent is True,'Serve approvazione esplicita dell’autore')
    io.require_current(project);need(project['mode'] in ('DESIGN','PATCH'),'Non modificare le regole durante la prova')
    validate_spec(project,spec);initial(spec);q=copy.deepcopy(project)
    existing=[m for m in q['sections']['materials'] if m['id']==MATERIAL]
    if existing and existing[0]['content']==io.canonical(spec).decode():return q
    q['sections']['materials']=[m for m in q['sections']['materials'] if m['id']!=MATERIAL]
    q['sections']['materials'].append({'id':MATERIAL,'title':'Procedure formalizzate approvate','content':io.canonical(spec).decode()})
    v=q['rules_version'].split('.');v[-1]=str(int(v[-1])+1);q['rules_version']='.'.join(v);q['revision']+=1
    q['changelog'].append('Formalizzazione delle procedure approvata; prove precedenti restano congelate.')
    return io.validate(q)
def get_spec(project):
    io.require_current(project);items=[m for m in project['sections']['materials'] if m['id']==MATERIAL]
    need(len(items)==1,'Nessuna procedura formalizzata approvata')
    return validate_spec(project,io.parse(items[0]['content'].encode()))

def env_for(spec,state,inputs):
    env={'state.'+k:v for k,v in state.items()};env.update({'input.'+k:v for k,v in inputs.items()})
    for d in spec['derived']:env['derived.'+d['id']]=evaluate(d['expr'],env)
    return env

def initial(spec):
    s={k:b['initial'] for k,b in spec['fields'].items()};env_for(spec,s,{});return s

def run_action(spec,state,name,inputs):
    need(type(name) is str and name in spec['actions'],'Azione non formalizzata')
    a=spec['actions'][name];shape(inputs,a['inputs']);shape(state,spec['fields'])
    for k,v in state.items(): bounded(v,spec['fields'][k])
    for k,v in inputs.items():bounded(v,a['inputs'][k])
    env=env_for(spec,state,inputs)
    for g in a['guards']:
        v=evaluate(g,env);need(v in (0,1),'Condizione non booleana');need(v==1,'Condizione non soddisfatta: nessuna modifica')
    # All effects see the same pre-action state; no hidden ordering.
    changes={e['field']:bounded(evaluate(e['expr'],env),spec['fields'][e['field']]) for e in a['effects']}
    q={**state,**changes};env_for(spec,q,{}) # Reject invalid derived values after changes.
    return q

def start(project,session_id):
    spec=get_spec(project);ident(session_id)
    return {'format':'DL-PLAY-1','project_id':project['project_id'],'rules_version':project['rules_version'],'spec_sha256':fingerprint(spec),'session_id':session_id,'events':[],'state':initial(spec)}

def replay(project,checkpoint):
    spec=get_spec(project);shape(checkpoint,{'format','project_id','rules_version','spec_sha256','session_id','events','state'})
    need(checkpoint['format']=='DL-PLAY-1' and checkpoint['project_id']==project['project_id'] and checkpoint['rules_version']==project['rules_version'] and checkpoint['spec_sha256']==fingerprint(spec),'Prova associata a un altro progetto o versione: recupera la copia precedente')
    ident(checkpoint['session_id']);state=initial(spec);seen=set()
    for e in seq(checkpoint['events'],MAX_EVENTS):
        shape(e,{'id','action','inputs'});k=ident(e['id']);need(k not in seen,'Evento duplicato');seen.add(k);state=run_action(spec,state,e['action'],e['inputs'])
    need(io.canonical(state)==io.canonical(checkpoint['state']),'Stato della prova incoerente con gli eventi')
    return spec,state

def step(project,checkpoint,event_id,action,inputs,*,expected_count):
    spec,state=replay(project,checkpoint);ident(event_id)
    e={'id':event_id,'action':action,'inputs':inputs}
    for old in checkpoint['events']:
        if old['id']==event_id:
            need(io.canonical(old)==io.canonical(e),'ID evento già usato con altri dati');return copy.deepcopy(checkpoint)
    need(type(expected_count) is int and expected_count==len(checkpoint['events']),'Stato superato: rileggi la prova')
    need(expected_count<MAX_EVENTS,'Limite prova raggiunto: salva e crea una nuova prova')
    q=copy.deepcopy(checkpoint);q['state']=run_action(spec,state,action,inputs);q['events'].append(copy.deepcopy(e));return q

def save_trial(project,checkpoint):
    replay(project,checkpoint);q=copy.deepcopy(project);key='dl-trial-'+checkpoint['session_id'];raw=io.canonical(checkpoint).decode()
    existing=[x for x in q['sections']['playtest'] if x['id']==key]
    if existing:
        old=io.parse(existing[0]['content'].encode());replay(project,old)
        need(old['events']==checkpoint['events'][:len(old['events'])],'Prova divergente: conserva una copia separata')
        if existing[0]['content']==raw:return q
    q['sections']['playtest']=[m for m in q['sections']['playtest'] if m['id']!=key]+[{'id':key,'title':'Prova isolata '+checkpoint['session_id'],'content':raw}]
    q['revision']+=1;return io.validate(q)

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
    for cmd in ('check','install','start','step','save-trial'):
        a=s.add_parser(cmd);a.add_argument('project')
        if cmd=='install':a.add_argument('spec');a.add_argument('destination');a.add_argument('--approved',action='store_true')
        if cmd=='start':a.add_argument('session_id');a.add_argument('destination')
        if cmd in ('step','save-trial'):a.add_argument('checkpoint');a.add_argument('destination')
        if cmd=='step':a.add_argument('event_id');a.add_argument('action');a.add_argument('inputs');a.add_argument('--expected-count',type=int,required=True)
    a=p.parse_args()
    try:
        project=io.read(a.project)
        if a.command=='check':get_spec(project);print('Procedure verificate')
        elif a.command=='install':io.export(install(project,io.parse_file(a.spec),consent=a.approved),a.destination)
        elif a.command=='start':io.write_new(a.destination,io.canonical(start(project,a.session_id)))
        elif a.command=='step':io.write_new(a.destination,io.canonical(step(project,io.parse_file(a.checkpoint),a.event_id,a.action,io.parse(a.inputs.encode()),expected_count=a.expected_count)))
        else:io.export(save_trial(project,io.parse_file(a.checkpoint)),a.destination)
    except (Invalid,OSError,ValueError,TypeError) as e:print('Operazione non eseguita:',e,file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())

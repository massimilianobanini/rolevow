"""RC5: bounded read-only regression cases and reachable-state audit of DL-RULES-1."""
import argparse, collections, copy, itertools, json, math, sys
from pathlib import Path
import project_io as io
import rule_engine as r

FORMAT='DL-TEST-1'
MAX_CASES=64
MAX_STEPS=64
MAX_INPUTS=64
MAX_ATTEMPTS=20000
MAX_WORK=3000000  # conservative upper bound on expression visits, not a time promise

def require_predicates(spec, predicates):
    refs={'state.'+x for x in spec['fields']} | {'derived.'+x['id'] for x in spec['derived']}
    for p in r.seq(predicates,32):
        r.shape(p,{'id','expr'}); r.ident(p['id']); r.expression(p['expr'],refs)
    r.need(len({p['id'] for p in predicates})==len(predicates),'ID controllo duplicato')

def predicate(spec,state,expr):
    v=r.evaluate(expr,r.env_for(spec,state,{})); r.need(v in (0,1),'Controllo non booleano'); return bool(v)

def call(spec,state,action,inputs):
    # Separate intentional guard/input rejection from a calculation/effect failure.
    if type(action) is not str or action not in spec['actions']: return 'unknown-action',None
    a=spec['actions'][action]
    try:
        r.shape(inputs,a['inputs'])
        for k,b in a['inputs'].items(): r.bounded(inputs[k],b)
    except r.Invalid: return 'invalid-input',None
    try:
        env=r.env_for(spec,state,inputs)
        for g in a['guards']:
            v=r.evaluate(g,env)
            if v not in (0,1): return 'rule-error',None
            if v==0: return 'blocked',None
        return 'ok',r.run_action(spec,state,action,inputs)
    except r.Invalid: return 'rule-error',None

def action_work(spec):
    derived_cost=sum(r.formula_nodes(d['expr']) for d in spec['derived'])
    costs={name:max(1,3*derived_cost+2*sum(r.formula_nodes(g) for g in a['guards'])+sum(r.formula_nodes(e['expr']) for e in a['effects'])) for name,a in spec['actions'].items()}
    return derived_cost,costs

def validate_cases(spec,cases):
    ids=set()
    r.need(bool(r.seq(cases,MAX_CASES)),'Serve almeno un caso di regressione')
    for c in cases:
        r.shape(c,{'id','steps'}); k=r.ident(c['id']); r.need(k not in ids,'ID caso duplicato'); ids.add(k)
        steps=r.seq(c['steps'],MAX_STEPS); r.need(bool(steps),'Caso vuoto')
        for s in steps:
            r.shape(s,{'action','inputs','expect'}); r.ident(s['action']); r.mapping(s['inputs'],16)
            e=s['expect']; r.shape(e,{'status','state'}); r.need(e['status'] in ('ok','blocked','invalid-input','unknown-action','rule-error'),'Esito atteso non valido')
            r.mapping(e['state']); r.need(set(e['state'])==set(spec['fields']),'Serve lo stato atteso completo')
            for k,v in e['state'].items(): r.integer(v)
    io.canonical(cases)

def regress(project,cases):
    spec=r.get_spec(project); validate_cases(spec,cases); result=[]
    derived_cost,costs=action_work(spec)
    work=sum(derived_cost+sum(costs.get(s['action'],1) for s in c['steps']) for c in cases)
    r.need(work<=MAX_WORK,'Regressione troppo estesa: suddividi i casi in gruppi più piccoli')
    for c in cases:
        state=r.initial(spec); rows=[]; first=None
        for i,s in enumerate(c['steps']):
            if first is not None: break # don't compound a divergent trajectory
            status,new=call(spec,state,s['action'],s['inputs']); state=new if status=='ok' else state
            actual={'status':status,'state':copy.deepcopy(state)}; passed=actual==s['expect']
            rows.append({'step':i+1,'actual':actual,'expected':s['expect'],'passed':passed})
            if not passed: first=i+1
        result.append({'id':c['id'],'passed':first is None,'first_failure':first,'steps_executed':len(rows),'steps_total':len(c['steps']),'steps':rows})
    return {'format':'DL-REGRESSION-1','project_id':project['project_id'],'rules_version':project['rules_version'],'spec_sha256':r.fingerprint(spec),'cases_sha256':io.digest(io.canonical(cases)),'passed':sum(x['passed'] for x in result),'total':len(result),'cases':result}

def compare(before,after,cases):
    lineage=after.get('lineage',{}) or {}
    r.need(before['project_id']==after['project_id'] or (lineage.get('kind')=='fork' and lineage.get('project_id')==before['project_id'] and lineage.get('sha256')==io.digest(io.canonical(before))),'Progetti non collegati: confronto non autorizzato')
    a,b=regress(before,cases),regress(after,cases); changes=[]
    for x,y in zip(a['cases'],b['cases']):
        label='regression' if x['passed'] and not y['passed'] else 'fixed' if y['passed'] and not x['passed'] else 'unchanged-pass' if x['passed'] else 'still-failing'
        changes.append({'id':x['id'],'change':label})
    return {'format':'DL-COMPARE-1','before':a,'after':b,'changes':changes}

def choices(spec):
    result=[]; sampled=[]
    for action,a in sorted(spec['actions'].items()):
        keys=sorted(a['inputs']); bounds=[a['inputs'][k] for k in keys]; count=math.prod(b['max']-b['min']+1 for b in bounds)
        if count<=MAX_INPUTS:
            vectors=itertools.product(*(range(b['min'],b['max']+1) for b in bounds))
        else:
            sampled.append(action)
            # Include all-min, all-max and all-mid, then varied individual axes.
            low=tuple(b['min'] for b in bounds); high=tuple(b['max'] for b in bounds); mid=tuple((a+b)//2 for a,b in zip(low,high))
            vv=[low,high,mid]
            for i in range(len(keys)):
                for v in (low[i],high[i]): vv.append(mid[:i]+(v,)+mid[i+1:])
            vectors=list(dict.fromkeys(vv))
        result.extend((action,dict(zip(keys,v))) for v in vectors)
    return result,sampled

def audit(project, *, invariants, terminal, depth=6, max_states=512, max_attempts=10000):
    spec=r.get_spec(project); require_predicates(spec,invariants); require_predicates(spec,terminal)
    r.need(type(depth) is int and 0<=depth<=32,'Profondità fuori limite')
    r.need(type(max_states) is int and 1<=max_states<=2048,'Numero stati fuori limite')
    r.need(type(max_attempts) is int and 1<=max_attempts<=MAX_ATTEMPTS,'Numero tentativi fuori limite')
    inputs,sampled=choices(spec); start=r.initial(spec); key=lambda s:tuple(sorted(s.items()))
    seen={key(start)}; q=collections.deque([(start,[])])
    paths={key(start):[]}; edges=collections.defaultdict(list)
    derived_cost,action_cost=action_work(spec)
    predicate_cost=sum(derived_cost+r.formula_nodes(x['expr']) for x in invariants+terminal)
    attempts=0; counts=collections.Counter(); findings={}; limits=set(); inspected=0;work=0
    if sampled: limits.add('input-sampling')
    def record(kind,label,state,path,**extra):
        k=(kind,label)
        if k not in findings: findings[k]={'kind':kind,'label':label,'state':state,'path':path,**extra}
    while q:
        state,path=q.popleft()
        if work+predicate_cost>MAX_WORK: limits.add('work-budget');break
        work+=predicate_cost;inspected+=1
        for p in invariants:
            try:
                if not predicate(spec,state,p['expr']): record('invariant-violation',p['id'],state,path)
            except r.Invalid:
                record('invalid-check',p['id'],state,path); limits.add('invalid-check')
        try: end=any([predicate(spec,state,p['expr']) for p in terminal])
        except r.Invalid:
            record('invalid-terminal','terminal',state,path); limits.add('invalid-terminal'); continue
        if end: counts['terminal-states']+=1; continue
        available=0; fully_inspected=True
        for action,args in inputs:
            if attempts>=max_attempts: limits.add('attempt-budget'); fully_inspected=False; break
            if work+action_cost[action]>MAX_WORK:limits.add('work-budget');fully_inspected=False;break
            work+=action_cost[action];attempts+=1; outcome,new=call(spec,state,action,args); counts[outcome]+=1
            move={'action':action,'inputs':args}
            if outcome=='rule-error': record('rule-error',action,state,path,attempt=move)
            if outcome!='ok': continue
            available+=1; k=key(new)
            if k==key(state): record('no-state-change',action,state,path,attempt=move)
            if k in seen:
                if k!=key(state): edges[key(state)].append((k,move))
                continue
            if len(path)>=depth: limits.add('depth'); continue
            if len(seen)>=max_states: limits.add('state-budget'); continue
            seen.add(k); paths[k]=path+[move]; edges[key(state)].append((k,move)); q.append((new,paths[k]))
        if fully_inspected and available==0:
            if not terminal: record('possible-no-modeled-action' if sampled else 'no-modeled-action','non classificato',state,path)
            elif not sampled: record('nonterminal-dead-end','nessuna azione valida',state,path)
            else: record('possible-dead-end','campione di input',state,path)
    # Report one reproducible multi-action cycle, without assuming that repetition is a defect.
    color={}; found=False
    for node in paths:
        if found: break
        if node in color: continue
        color[node]=1; stack=[(node,iter(edges[node]))]; active={node:0}; moves=[]
        while stack:
            u,it=stack[-1]
            try: v,move=next(it)
            except StopIteration:
                color[u]=2; active.pop(u); stack.pop()
                if moves: moves.pop()
                continue
            if color.get(v)==1:
                cycle=moves[active[v]:]+[move]
                # Avoid oversized evidence; a long cycle may still exist.
                if len(cycle)<=64:
                    record('repeatable-state-cycle','ciclo osservato',dict(v),paths[v],cycle=cycle); found=True; break
                limits.add('cycle-witness-budget')
            elif v not in color:
                color[v]=1; active[v]=len(stack); moves.append(move); stack.append((v,iter(edges[v])))
    return {'format':'DL-AUDIT-1','project_id':project['project_id'],'rules_version':project['rules_version'],'spec_sha256':r.fingerprint(spec),'method':'reachable-state search, deterministic inputs','scope':{'depth':depth,'max_states':max_states,'max_attempts':max_attempts,'terminal':terminal,'invariants':invariants},'sampled_actions':sampled,'complete_within_formal_model':not limits,'limitations':sorted(limits),'states_seen':len(seen),'states_inspected':inspected,'attempts':attempts,'work_units':work,'outcomes':dict(counts),'findings':list(findings.values()),'caveat':'Only the formal model; no claim about fun, narrative options, global balance or infinite resources.'}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('project'); p.add_argument('request'); p.add_argument('--compare-with'); p.add_argument('--output'); a=p.parse_args()
    try:
        project=io.read(a.project); request=io.parse_file(a.request); r.need(type(request) is dict and request.get('format')==FORMAT,'Richiesta non valida')
        cmd=request.get('kind')
        if cmd=='regression':
            r.shape(request,{'format','kind','cases'}); out=compare(project,io.read(a.compare_with),request['cases']) if a.compare_with else regress(project,request['cases'])
        elif cmd=='audit':
            r.shape(request,{'format','kind','invariants','terminal','depth','max_states','max_attempts'}); r.need(a.compare_with is None,'Confronto disponibile solo per casi di regressione'); out=audit(project,**{k:v for k,v in request.items() if k not in ('format','kind')})
        else: raise r.Invalid('Tipo di test non supportato')
        raw=io.canonical(out)
        if a.output: io.write_new(a.output,raw)
        else: print(raw.decode())
    except (ValueError,OSError,TypeError,KeyError,RecursionError) as e:
        print('Test non eseguito: '+str(e),file=sys.stderr); return 2
    return 0
if __name__=='__main__': sys.exit(main())

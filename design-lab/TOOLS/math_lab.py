"""Bounded, exact probability calculations and seeded simulation; no arbitrary code."""
from collections import Counter, defaultdict
from fractions import Fraction
import json, random, math, sys, re
import project_io as pio
from pathlib import Path

class Invalid(ValueError): pass

def integer(x, lo, hi):
    if type(x) is not int or not lo <= x <= hi: raise Invalid(f'Integer required between {lo} and {hi}')
    return x

def rational(x):
    if type(x) not in (int,str) or len(str(x))>40 or not re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',str(x)): raise Invalid('Rational probability required, e.g. 3/5')
    try: q=Fraction(x)
    except (ValueError, ZeroDivisionError, OverflowError) as e: raise Invalid('Invalid fraction') from e
    if q<0 or q>1 or q.denominator>10**9: raise Invalid('Probability out of bounds')
    return q

def dice(n,sides,bonus=0,mode='sum'):
    integer(n,1,30); integer(sides,2,100); integer(bonus,-10000,10000)
    if mode=='sum':
        c=Counter({0:1})
        for _ in range(n):
            # sliding window convolution
            d=Counter(); running=0
            for k in range(min(c)+1,max(c)+sides+1):
                running+=c.get(k-1,0)-c.get(k-sides-1,0)
                d[k]=running
            c=d
    elif mode=='max': c={i:i**n-(i-1)**n for i in range(1,sides+1)}
    elif mode=='min': c={i:(sides-i+1)**n-(sides-i)**n for i in range(1,sides+1)}
    else: raise Invalid('Supported modes: sum, max, min')
    return {i+bonus:Fraction(w,sides**n) for i,w in c.items()}

def check_dist(d):
    if not isinstance(d,dict) or not d or len(d)>3000: raise Invalid('Empty or oversized distribution')
    if any(type(k) is not int or not isinstance(p,Fraction) or p<0 for k,p in d.items()) or sum(d.values())!=1: raise Invalid('Distribution not normalized')
    return d

def tail(d,target):
    check_dist(d); integer(target,-100000,100000)
    return sum((p for x,p in d.items() if x>=target),Fraction(0))

def expected(d):
    check_dist(d); return sum((x*p for x,p in d.items()),Fraction(0))

def bands(d,thresholds):
    check_dist(d)
    if not isinstance(thresholds,list) or len(thresholds)>20: raise Invalid('Invalid thresholds')
    for t in thresholds: integer(t,-100000,100000)
    if thresholds!=sorted(set(thresholds)): raise Invalid('Strictly increasing thresholds required')
    out=[Fraction(0)]*(len(thresholds)+1)
    for x,p in d.items(): out[sum(x>=t for t in thresholds)]+=p
    return out

def opposed(a,b):
    check_dist(a);check_dist(b)
    # CDF of B, avoiding quadratic enumeration
    keys=sorted(b); j=0; below=Fraction(0); win=Fraction(0); tie=Fraction(0)
    for x,p in sorted(a.items()):
        while j<len(keys) and keys[j]<x: below+=b[keys[j]];j+=1
        win+=p*below;tie+=p*b.get(x,0)
    return {'win':win,'tie':tie,'loss':1-win-tie}

def damage(d, hit, armor=0):
    check_dist(d); hit=rational(hit);integer(armor,0,100000)
    out=defaultdict(Fraction);out[0]=1-hit
    for x,p in d.items():out[max(0,x-armor)]+=p*hit
    return dict(out)

def successes(probs,k):
    if not isinstance(probs,list) or not 1<=len(probs)<=60: raise Invalid('1 to 60 trials required')
    integer(k,0,len(probs)); d=[Fraction(1)]
    for p in map(rational,probs):
        nxt=[Fraction(0)]*(len(d)+1)
        for i,v in enumerate(d):nxt[i]+=v*(1-p);nxt[i+1]+=v*p
        d=nxt
    return {'distribution':d,'success':sum(d[k:],Fraction(0))}

def conditional(model):
    """Finite state graph, explicit conditional transition weights; horizon bounded."""
    if not isinstance(model,dict) or set(model)!={'initial','success','steps','transitions'}:raise Invalid('Invalid conditional model')
    trans=model['transitions']; steps=integer(model['steps'],0,60)
    if not isinstance(trans,dict) or not 1<=len(trans)<=50:raise Invalid('1 to 50 states required')
    if any(type(s) is not str or not s or len(s)>80 for s in trans):raise Invalid('Invalid state name')
    initial=model['initial'];success=model['success']
    if type(initial) is not str or initial not in trans or not isinstance(success,list) or any(type(s) is not str or s not in trans for s in success):raise Invalid('Unknown state')
    rows={}
    for s,row in trans.items():
        if not isinstance(row,dict) or not row or any(t not in trans for t in row):raise Invalid('Unknown transition')
        rows[s]={t:rational(p) for t,p in row.items()}
        if sum(rows[s].values())!=1:raise Invalid('State probabilities must sum to 1')
    # Bound exact-arithmetic complexity across every transition.
    denominator=1
    for row in rows.values():
        for q in row.values():
            denominator=math.lcm(denominator,q.denominator)
            if denominator>10**9:raise Invalid('Model common denominator too large')
    d={initial:Fraction(1)}
    for _ in range(steps):
        nxt=defaultdict(Fraction)
        for s,p in d.items():
            for t,q in rows[s].items():nxt[t]+=p*q
        d=dict(nxt)
    return {'distribution':d,'success':sum((d.get(s,0) for s in set(success)),Fraction(0))}

def monte_carlo(n,sides,target,bonus=0,mode='sum',trials=10000,seed=0):
    d=dice(n,sides,bonus,mode); exact=tail(d,target);integer(trials,1,200000);integer(seed,0,2**64-1)
    if n*trials>3000000:raise Invalid('Too many rolls per simulation')
    rng=random.Random(seed); hits=0
    for _ in range(trials):
        rolls=[rng.randint(1,sides) for _ in range(n)]
        val={'sum':sum,'max':max,'min':min}[mode](rolls)+bonus
        hits+=val>=target
    p=hits/trials; z=1.959963984540054; den=1+z*z/trials; center=(p+z*z/(2*trials))/den; half=z*math.sqrt(p*(1-p)/trials+z*z/(4*trials**2))/den
    return {'trials':trials,'seed':seed,'hits':hits,'estimate':Fraction(hits,trials),'wilson95':[max(0,center-half),min(1,center+half)],'exact':exact,'rng':'Python random.Random; versione runtime rilevante'}

def resource_path(initial,delta,steps,cap=None):
    integer(initial,0,10**9);integer(delta,-10**9,10**9);integer(steps,0,10000)
    if cap is not None:integer(cap,initial,10**9)
    values=[initial];blocked=None
    for i in range(steps):
        v=values[-1]+delta
        if v<0:blocked=i+1;break
        values.append(min(cap,v) if cap is not None else v)
    return {'values':values,'blocked_at':blocked,'positive_repeatable_delta':delta>0 and cap is None,'assumption':'azione ripetibile, delta costante, nessun altro costo; non prova un abuso nel gioco reale'}

# Extended exact distributions: bounded work, no eval or implicit system rules.
def compose_pool(groups, bonus=0):
    if not isinstance(groups,list) or not 1<=len(groups)<=16: raise Invalid('1 to 16 groups required')
    integer(bonus,-10000,10000)
    result={0:Fraction(1)}; work=0
    for g in groups:
        if not isinstance(g,dict) or not {'n','sides'}<=set(g)<={'n','sides','keep','direction','reroll_below','explode_limit'}: raise Invalid('Invalid dice group')
        n=integer(g['n'],1,30); sides=integer(g['sides'],2,100)
        if 'keep' in g or 'direction' in g:
            if 'reroll_below' in g or 'explode_limit' in g: raise Invalid('Keep combined with transformations is unsupported')
            k=integer(g.get('keep',n),1,n); direction=g.get('direction','high')
            if direction not in ('high','low'): raise Invalid('Invalid keep direction')
            # DP by counts of each face; select exactly k, binomial placements.
            if k==n: part=dice(n,sides)
            elif k==1: part=dice(n,sides,mode='max' if direction=='high' else 'min')
            else:
                state={(0,0,0):1}
                faces=range(sides,0,-1) if direction=='high' else range(1,sides+1)
                for face in faces:
                    nxt=defaultdict(int)
                    for (used,kept,total),w in state.items():
                        for c in range(n-used+1):
                            work+=1
                            if work>500000: raise Invalid('Exact-computation budget exceeded')
                            take=min(c,k-kept)
                            nxt[(used+c,kept+take,total+face*take)]+=w*math.comb(n-used,c)
                    state=nxt
                part={total:Fraction(w,sides**n) for (used,kept,total),w in state.items() if used==n and kept==k}
        else:
            # Single reroll below threshold, then keep second. Explosions capped by explicit extra-roll count.
            threshold=integer(g.get('reroll_below',1),1,sides+1)
            limit=integer(g.get('explode_limit',0),0,8)
            if threshold>1 and limit: raise Invalid('Reroll/explosion combination unsupported')
            one={x:Fraction(1,sides) for x in range(1,sides+1)}
            if threshold>1:
                p=Fraction(threshold-1,sides)
                one={x:p/Fraction(sides)+(Fraction(1,sides) if x>=threshold else 0) for x in one}
            if limit:
                one=defaultdict(Fraction)
                for extra in range(limit+1):
                    for x in range(1,sides+1 if extra==limit else sides):
                        one[extra*sides+x]+=Fraction(1,sides**(extra+1))
                one=dict(one)
            part={0:Fraction(1)}
            if threshold==1 and not limit: part=dice(n,sides)
            else:
                for _ in range(n):
                    work+=len(part)*len(one)
                    if work>500000: raise Invalid('Exact-computation budget exceeded')
                    part=_convolve(part,one)
        work+=len(result)*len(part)
        if work>500000: raise Invalid('Exact-computation budget exceeded')
        result=_convolve(result,part)
    return check_dist({x+bonus:p for x,p in result.items()})

def _convolve(a,b):
    out=defaultdict(Fraction)
    for x,p in a.items():
        for y,q in b.items(): out[x+y]+=p*q
    return check_dist(dict(out))

def distribution_stats(d,quantiles):
    check_dist(d)
    if not isinstance(quantiles,list) or len(quantiles)>20: raise Invalid('Invalid quantiles')
    qs=[rational(q) for q in quantiles]; mean=expected(d); ordered=sorted(d.items())
    out=[]
    for q in qs:
        cumulative=Fraction(0)
        for x,p in ordered:
            cumulative+=p
            if cumulative>=q: out.append({'q':q,'value':x}); break
    return {'mean':mean,'variance':sum((p*(x-mean)**2 for x,p in d.items()),Fraction(0)), 'quantiles':out}

def mix_outcomes(outcomes):
    # Explicit mutually exclusive outcome weights, no automatic natural-1/20 or critical rule.
    if not isinstance(outcomes,list) or not 1<=len(outcomes)<=16: raise Invalid('Invalid outcomes')
    weights=[]; out=defaultdict(Fraction); work=0
    for o in outcomes:
        if not isinstance(o,dict) or set(o) not in ({'weight','constant'},{'weight','groups','bonus'}): raise Invalid('Invalid outcome')
        w=rational(o['weight']); weights.append(w)
        d={integer(o['constant'],-100000,100000):Fraction(1)} if 'constant' in o else compose_pool(o['groups'],o['bonus'])
        work+=len(d)
        if work>48000: raise Invalid('Outcome budget exceeded')
        for x,p in d.items(): out[x]+=p*w
    if sum(weights)!=1: raise Invalid('Outcome weights must sum to 1')
    return check_dist({x:p for x,p in out.items() if p})

def policy_model(p):
    """Finite, explicitly chosen time-dependent policy, exact state/reward model.
    No automatic player decisions; transitions and rewards are provided by the caller.
    """
    if set(p) not in ({'initial','success','steps','actions','policy'},{'initial','success','steps','actions','policy','simulate'}): raise Invalid('Invalid policy model')
    actions=p['actions']; steps=integer(p['steps'],0,60)
    if not isinstance(actions,dict) or not 1<=len(actions)<=40 or any(type(s) is not str or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',s) for s in actions): raise Invalid('Invalid states')
    initial=p['initial'];success=p['success'];policy=p['policy']
    if type(initial) is not str or initial not in actions or not isinstance(success,list) or any(type(x) is not str or x not in actions for x in success): raise Invalid('Unknown state')
    success=set(success)
    if not isinstance(policy,list) or len(policy)!=steps: raise Invalid('Specify one policy per step')
    rows={}; denom=1; work=0
    for state,choices in actions.items():
        if not isinstance(choices,dict) or not 1<=len(choices)<=12: raise Invalid('Invalid actions')
        rows[state]={}
        for action,outcomes in choices.items():
            if type(action) is not str or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',action) or not isinstance(outcomes,list) or not 1<=len(outcomes)<=32: raise Invalid('Invalid outcomes')
            row=[]
            for o in outcomes:
                if not isinstance(o,dict) or set(o)!={'next','p','reward'} or type(o['next']) is not str or o['next'] not in actions: raise Invalid('Invalid transition')
                q=rational(o['p']);reward=integer(o['reward'],-100000,100000);denom=math.lcm(denom,q.denominator)
                if denom>10**9: raise Invalid('Common denominator too large')
                row.append((o['next'],q,reward))
            if sum(q for _,q,_ in row)!=1: raise Invalid('Weights not normalized')
            rows[state][action]=row
    for pol in policy:
        if not isinstance(pol,dict) or set(pol)!=set(actions)-success or any(type(a) is not str or a not in rows[st] for st,a in pol.items()): raise Invalid('Incomplete policy or unknown action')
    d={initial:Fraction(1)};reward=Fraction(0);history=[sum(v for k,v in d.items() if k in success)]
    for pol in policy:
        nxt=defaultdict(Fraction)
        for st,v in d.items():
            if st in success: nxt[st]+=v;continue
            for dest,q,r in rows[st][pol[st]]:
                work+=1
                if work>100000: raise Invalid('Transition budget exceeded')
                if q: nxt[dest]+=v*q; reward+=v*q*r
        d=dict(nxt);history.append(sum(v for k,v in d.items() if k in success))
    result={'distribution':d,'success_by_step':history,'success_within_horizon':history[-1],'expected_total_reward':reward,'assumption':'Stati di successo assorbenti; policy esplicita, nessuna scelta del PG inferita.'}
    if 'simulate' in p:
        sim=p['simulate']
        if not isinstance(sim,dict) or set(sim)!={'trials','seed'}:raise Invalid('Invalid simulation')
        n=integer(sim['trials'],1,100000);seed=integer(sim['seed'],0,2**64-1)
        if n*steps>1000000:raise Invalid('Simulation budget exceeded')
        rng=random.Random(seed);hits=total_reward=0
        weighted={st:{a:[(dst,int(q*denom),r) for dst,q,r in row] for a,row in choices.items()} for st,choices in rows.items()}
        for _ in range(n):
            st=initial
            for pol in policy:
                if st in success:break
                draw=rng.randrange(denom)
                for dest,w,r in weighted[st][pol[st]]:
                    if draw<w:st=dest;total_reward+=r;break
                    draw-=w
            hits+=st in success
        prop=hits/n;z=1.959963984540054;den=1+z*z/n;mid=(prop+z*z/(2*n))/den;half=z*math.sqrt(prop*(1-prop)/n+z*z/(4*n*n))/den
        result['simulation']={'trials':n,'seed':seed,'hits':hits,'estimate':Fraction(hits,n),'mean_reward':Fraction(total_reward,n),'wilson95':[max(0,mid-half),min(1,mid+half)],'python':sys.version.split()[0],'rng':'Python random.Random; simulazione, non tiro live'}
    return result


def joint_outcomes(p):
    """Explicit correlated outcomes, weighted integer observations, no RAW assumptions."""
    if set(p)!={'outcomes'} or not isinstance(p['outcomes'],list) or not 1<=len(p['outcomes'])<=1000: raise Invalid('Invalid joint outcomes')
    d=defaultdict(Fraction); ex=ey=exy=Fraction(0); denom=1
    for o in p['outcomes']:
        if not isinstance(o,dict) or set(o)!={'p','x','y'}: raise Invalid('Invalid joint outcome')
        q=rational(o['p']);x=integer(o['x'],-100000,100000);y=integer(o['y'],-100000,100000)
        denom=math.lcm(denom,q.denominator)
        if denom>10**9: raise Invalid('Common denominator too large')
        d[x+y]+=q;ex+=q*x;ey+=q*y;exy+=q*x*y
    if sum(d.values())!=1: raise Invalid('Weights not normalized')
    d={k:v for k,v in d.items() if v};return {'mean_x':ex,'mean_y':ey,'covariance':exy-ex*ey,'sum':distribution_stats(d,[]),'sum_distribution':d}


def sensitivity(p):
    if set(p)!={'groups','targets','bonuses'} or not isinstance(p['targets'],list) or not isinstance(p['bonuses'],list) or not 1<=len(p['targets'])*len(p['bonuses'])<=200: raise Invalid('Invalid sensitivity grid')
    d=compose_pool(p['groups']);base=expected(d);rows=[]
    for b in p['bonuses']:
        integer(b,-10000,10000)
        for t in p['targets']:
            integer(t,-90000,90000);rows.append({'bonus':b,'target':t,'mean':base+b,'success':tail(d,t-b)})
    return {'rows':rows}


def csv_result(result):
    """Only numeric distributions/rows; CSV formula injection not possible."""
    import csv,io
    buf=io.StringIO();w=csv.writer(buf,lineterminator='\n')
    rows=result.get('rows');dist=result.get('distribution',result.get('sum_distribution'))
    def cell(x):
        if isinstance(x,Fraction): return str(x)
        if type(x) is int:return str(x)
        raise Invalid('CSV supports numeric values only')
    if isinstance(rows,list) and rows:
        keys=list(rows[0]);w.writerow(keys)
        for row in rows:
            if list(row)!=keys:raise Invalid('Incompatible rows')
            w.writerow([cell(row[k]) for k in keys])
    elif isinstance(dist,dict) and all(type(k) is int for k in dist):
        w.writerow(['outcome','probability_exact','probability_decimal'])
        for k,q in sorted(dist.items()):w.writerow([cell(k),cell(q),float(q)])
    else: raise Invalid('CSV unavailable for this result')
    return buf.getvalue()

def analyze(req):
    if not isinstance(req,dict) or type(req.get('kind')) is not str:raise Invalid('Invalid request')
    def dist(x):
        if not isinstance(x,dict):raise Invalid('Specify dice')
        return dice(**x)
    k=req['kind']; p={a:b for a,b in req.items() if a!='kind'}
    if k=='policy':return policy_model(p)
    if k=='joint':return joint_outcomes(p)
    if k=='sensitivity':return sensitivity(p)
    if k=='pool' and {'groups'}<=set(p)<={'groups','bonus','target','quantiles','detail'}:
        d=compose_pool(p['groups'],p.get('bonus',0)); result=distribution_stats(d,p.get('quantiles',[]))
        if 'target' in p: result['success']=tail(d,p['target'])
        if 'detail' in p and type(p['detail']) is not bool: raise Invalid('detail must be boolean')
        if p.get('detail',False): result['distribution']=d
        return result
    if k=='mixture' and {'outcomes'}<=set(p)<={'outcomes','quantiles','detail'}:
        d=mix_outcomes(p['outcomes']); result=distribution_stats(d,p.get('quantiles',[]))
        if 'detail' in p and type(p['detail']) is not bool: raise Invalid('detail must be boolean')
        if p.get('detail',False): result['distribution']=d
        return result
    if k=='dice':
        if 'target' not in p or not {'n','sides'}<=set(p)<={'n','sides','target','bonus','mode'}:raise Invalid('Specify dice and target')
        target=p.pop('target');d=dist(p);return {'distribution':d,'success':tail(d,target),'mean':expected(d)}
    if k=='bands' and set(p)=={'dice','thresholds'}:return {'probabilities':bands(dist(p['dice']),p['thresholds'])}
    if k=='opposed' and set(p)=={'a','b'}:return opposed(dist(p['a']),dist(p['b']))
    if k=='damage' and {'dice','hit'}<=set(p)<={'dice','hit','armor'}:
        d=damage(dist(p['dice']),p['hit'],p.get('armor',0));return {'distribution':d,'mean':expected(d)}
    if k=='independent':return successes(**p)
    if k=='conditional':return conditional(p)
    if k=='monte_carlo':return monte_carlo(**p)
    if k=='resource':return resource_path(**p)
    if k=='compare':
        if set(p)!={'a','b','targets'} or not isinstance(p['targets'],list) or not 1<=len(p['targets'])<=100:raise Invalid('Invalid comparison')
        a,b=dist(p['a']),dist(p['b']);return {'rows':[{'target':t,'a':tail(a,t),'b':tail(b,t),'delta_b_minus_a':tail(b,t)-tail(a,t)} for t in p['targets']]}
    raise Invalid('Unsupported analysis')

def serialize(x):
    if isinstance(x,Fraction):return {'fraction':str(x),'decimal':float(x)}
    if isinstance(x,dict):return {str(k):serialize(v) for k,v in x.items()}
    if isinstance(x,list):return [serialize(v) for v in x]
    return x

def main():
    if len(sys.argv) not in (2,3) or len(sys.argv)==3 and sys.argv[2]!='--csv':raise SystemExit('Technical usage: math_lab.py request.json [--csv]')
    try:
        req=pio.parse_file(sys.argv[1],100000);result=analyze(req)
        if len(sys.argv)==3:
            print(csv_result(result),end='');return
        print(json.dumps({'model':'DL-MATH-1','request':req,'result':serialize(result)},ensure_ascii=False,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:raise SystemExit(f'Analysis not performed: {e}')
if __name__=='__main__':main()

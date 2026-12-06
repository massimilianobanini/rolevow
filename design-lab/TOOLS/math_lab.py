"""Bounded, exact probability calculations and seeded simulation; no arbitrary code."""
from collections import Counter, defaultdict
from fractions import Fraction
import json, random, math, sys, re
import project_io as pio
from pathlib import Path

class Invalid(ValueError): pass

def integer(x, lo, hi):
    if type(x) is not int or not lo <= x <= hi: raise Invalid(f'Intero richiesto tra {lo} e {hi}')
    return x

def rational(x):
    if type(x) not in (int,str) or len(str(x))>40 or not re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',str(x)): raise Invalid('Probabilità razionale richiesta, es. 3/5')
    try: q=Fraction(x)
    except (ValueError, ZeroDivisionError, OverflowError) as e: raise Invalid('Frazione non valida') from e
    if q<0 or q>1 or q.denominator>10**9: raise Invalid('Probabilità fuori limite')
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
    else: raise Invalid('Modalità supportate: sum, max, min')
    return {i+bonus:Fraction(w,sides**n) for i,w in c.items()}

def check_dist(d):
    if not isinstance(d,dict) or not d or len(d)>3000: raise Invalid('Distribuzione vuota o troppo grande')
    if any(type(k) is not int or not isinstance(p,Fraction) or p<0 for k,p in d.items()) or sum(d.values())!=1: raise Invalid('Distribuzione non normalizzata')
    return d

def tail(d,target):
    check_dist(d); integer(target,-100000,100000)
    return sum((p for x,p in d.items() if x>=target),Fraction(0))

def expected(d):
    check_dist(d); return sum((x*p for x,p in d.items()),Fraction(0))

def bands(d,thresholds):
    check_dist(d)
    if not isinstance(thresholds,list) or len(thresholds)>20: raise Invalid('Soglie non valide')
    for t in thresholds: integer(t,-100000,100000)
    if thresholds!=sorted(set(thresholds)): raise Invalid('Soglie strettamente crescenti richieste')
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
    if not isinstance(probs,list) or not 1<=len(probs)<=60: raise Invalid('Da 1 a 60 prove')
    integer(k,0,len(probs)); d=[Fraction(1)]
    for p in map(rational,probs):
        nxt=[Fraction(0)]*(len(d)+1)
        for i,v in enumerate(d):nxt[i]+=v*(1-p);nxt[i+1]+=v*p
        d=nxt
    return {'distribution':d,'success':sum(d[k:],Fraction(0))}

def conditional(model):
    """Finite state graph, explicit conditional transition weights; horizon bounded."""
    if not isinstance(model,dict) or set(model)!={'initial','success','steps','transitions'}:raise Invalid('Modello condizionato non valido')
    trans=model['transitions']; steps=integer(model['steps'],0,60)
    if not isinstance(trans,dict) or not 1<=len(trans)<=50:raise Invalid('Da 1 a 50 stati')
    if any(type(s) is not str or not s or len(s)>80 for s in trans):raise Invalid('Nome di stato non valido')
    initial=model['initial'];success=model['success']
    if type(initial) is not str or initial not in trans or not isinstance(success,list) or any(type(s) is not str or s not in trans for s in success):raise Invalid('Stato sconosciuto')
    rows={}
    for s,row in trans.items():
        if not isinstance(row,dict) or not row or any(t not in trans for t in row):raise Invalid('Transizione sconosciuta')
        rows[s]={t:rational(p) for t,p in row.items()}
        if sum(rows[s].values())!=1:raise Invalid('Le probabilità di uno stato devono sommare a 1')
    # Bound exact-arithmetic complexity across every transition.
    denominator=1
    for row in rows.values():
        for q in row.values():
            denominator=math.lcm(denominator,q.denominator)
            if denominator>10**9:raise Invalid('Denominatore comune del modello troppo grande')
    d={initial:Fraction(1)}
    for _ in range(steps):
        nxt=defaultdict(Fraction)
        for s,p in d.items():
            for t,q in rows[s].items():nxt[t]+=p*q
        d=dict(nxt)
    return {'distribution':d,'success':sum((d.get(s,0) for s in set(success)),Fraction(0))}

def monte_carlo(n,sides,target,bonus=0,mode='sum',trials=10000,seed=0):
    d=dice(n,sides,bonus,mode); exact=tail(d,target);integer(trials,1,200000);integer(seed,0,2**64-1)
    if n*trials>3000000:raise Invalid('Troppi tiri per simulazione')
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

def analyze(req):
    if not isinstance(req,dict) or type(req.get('kind')) is not str:raise Invalid('Richiesta non valida')
    def dist(x):
        if not isinstance(x,dict):raise Invalid('Specificare i dadi')
        return dice(**x)
    k=req['kind']; p={a:b for a,b in req.items() if a!='kind'}
    if k=='dice':
        if 'target' not in p or not {'n','sides'}<=set(p)<={'n','sides','target','bonus','mode'}:raise Invalid('Specificare dadi e difficoltà')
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
        if set(p)!={'a','b','targets'} or not isinstance(p['targets'],list) or not 1<=len(p['targets'])<=100:raise Invalid('Confronto non valido')
        a,b=dist(p['a']),dist(p['b']);return {'rows':[{'target':t,'a':tail(a,t),'b':tail(b,t),'delta_b_minus_a':tail(b,t)-tail(a,t)} for t in p['targets']]}
    raise Invalid('Analisi non supportata')

def serialize(x):
    if isinstance(x,Fraction):return {'fraction':str(x),'decimal':float(x)}
    if isinstance(x,dict):return {str(k):serialize(v) for k,v in x.items()}
    if isinstance(x,list):return [serialize(v) for v in x]
    return x

def main():
    if len(sys.argv)!=2:raise SystemExit('Uso tecnico: math_lab.py richiesta.json')
    try:
        req=pio.parse_file(sys.argv[1],100000);result=analyze(req)
        print(json.dumps({'model':'DL-MATH-1','request':req,'result':serialize(result)},ensure_ascii=False,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:raise SystemExit(f'Analisi non eseguita: {e}')
if __name__=='__main__':main()

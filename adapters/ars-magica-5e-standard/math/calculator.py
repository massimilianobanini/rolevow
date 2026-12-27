"""Scoped calculations; no RNG or state mutation. See README and LICENSE-NOTICE.
English adaptation of https://github.com/massimilianobanini/divertoscopio/blob/4de7b730b691338e2d68f59a71c93e738847ff2d/adapters/ars-magica-5e-standard/math/calculator.py
"""
from dataclasses import dataclass
from fractions import Fraction
from math import comb, isqrt
from typing import Iterable

def integer(x,name='value',minimum=None):
    if type(x) is not int or (minimum is not None and x<minimum):
        raise ValueError(f'{name}: integer required'+(f' >= {minimum}' if minimum is not None else ''))
    return x

def face(x):
    integer(x,'d10',0)
    if x>9: raise ValueError('d10 face must be 0..9')
    return x

def simple_die(raw): return face(raw) or 10

@dataclass(frozen=True)
class Stress:
    value: int
    botches: int
    rolls: tuple[int,...]
    botch_rolls: tuple[int,...]

def stress_die(rolls: Iterable[int],botch_count: int,botch_rolls: Iterable[int]=()) -> Stress:
    integer(botch_count,'botch_count',0)
    rolls=tuple(map(face,rolls));checks=tuple(map(face,botch_rolls))
    if not rolls: raise ValueError('missing stress roll')
    if rolls[0]==0:
        if len(rolls)!=1 or len(checks)!=botch_count: raise ValueError('invalid botch transcript')
        return Stress(0,checks.count(0),rolls,checks)
    if checks: raise ValueError('unexpected botch dice')
    if rolls[-1]==1 or any(x!=1 for x in rolls[:-1]): raise ValueError('incomplete or excess explosion transcript')
    return Stress((rolls[-1] or 10)*2**(len(rolls)-1),0,rolls,checks)

def stress_total(base: int,result: Stress)->int:
    integer(base,'base')
    return 0 if result.botches else base+result.value

def botch_probability(n: int)->Fraction:
    integer(n,'botch_count',0)
    return (1-Fraction(9,10)**n)/10

def botch_severity_probability(n: int,k: int)->Fraction:
    integer(n,'botch_count',0);integer(k,'severity',0)
    if k==0:return 1-botch_probability(n)
    if k>n:return Fraction(0)
    return Fraction(comb(n,k)*9**(n-k),10**(n+1))

def stress_success_probability(base: int,ease: int,n: int)->Fraction:
    integer(base,'base');integer(ease,'ease');integer(n,'botch_count',0)
    need=ease-base;p=Fraction(sum(x>=need for x in range(2,10)),10)
    if need<=0:p+=Fraction(9,10)**n/10
    k=1
    while 2*(2**k)<need:
        p+=Fraction(sum(x*2**k>=need for x in range(2,11)),10**(k+1));k+=1
    return p+Fraction(1,10**k)

def xp_required(score: int,kind: str)->int:
    integer(score,'score',0)
    if kind not in ('art','ability'):raise ValueError('unknown advancement kind')
    return score*(score+1)//2*(1 if kind=='art' else 5)

def xp_score(xp: int,kind: str)->tuple[int,int]:
    integer(xp,'xp',0)
    if kind not in ('art','ability'):raise ValueError('unknown advancement kind')
    scale=1 if kind=='art' else 5;score=(isqrt(1+8*(xp//scale))-1)//2
    return score,xp-xp_required(score,kind)

def grant_xp(current: int,gain: int,kind: str,limit: int|None=None)->tuple[int,int]:
    integer(current,'current',0);integer(gain,'gain',0);xp_required(0,kind)
    if limit is not None:
        cap=xp_required(limit,kind);gain=min(gain,max(0,cap-current))
    return current+gain,gain

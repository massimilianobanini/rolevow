"""Scoped calculations only: no generated rolls or state mutations.
See local README and LICENSE-NOTICE. English adaptation of public Divertoscopio
4de7b730b691338e2d68f59a71c93e738847ff2d; functional code preserved.
"""
from fractions import Fraction
from collections import Counter
from itertools import product

def integer(x, name, lo=0, hi=None):
    if type(x) is not int or x < lo or (hi is not None and x > hi):
        raise ValueError(f'{name}: invalid integer')
    return x


def resolve_pool(dice,cut=0):
    dice=tuple(dice);integer(len(dice),'pool',1,6);integer(cut,'cut',0,len(dice)-1)
    for d in dice:integer(d,'die',1,6)
    ordered=sorted(dice,reverse=True);kept=tuple(ordered[cut:]);high=max(kept)
    return {'kept':kept,'removed':tuple(ordered[:cut]),'highest':high,'outcome':'disaster' if high<=3 else 'conflict' if high<=5 else 'triumph','twist':len(set(kept))<len(kept)}

def distribution(pool,cut=0):
    integer(pool,'pool',1,6);integer(cut,'cut',0,pool-1);counts=Counter()
    for dice in product(range(1,7),repeat=pool):
        r=resolve_pool(dice,cut);counts[r['outcome'],r['twist']]+=1
    return {k:Fraction(v,6**pool) for k,v in counts.items()}

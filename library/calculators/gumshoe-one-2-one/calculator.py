"""Scoped calculations; no RNG or state mutation. See README and LICENSE-NOTICE.
English adaptation of https://github.com/massimilianobanini/divertoscopio/blob/4de7b730b691338e2d68f59a71c93e738847ff2d/library/calculators/gumshoe-one-2-one/calculator.py
"""
from fractions import Fraction
from collections import Counter
from itertools import product

def band(total,hold,advance):
    if any(type(x) is not int for x in (total,hold,advance)) or hold>=advance:raise ValueError('thresholds')
    return 'advance' if total>=advance else 'hold' if total>=hold else 'setback'

def challenge(dice,modifier,hold,advance,allowed):
    dice=tuple(dice)
    if type(allowed) is not int or allowed<1 or allowed>6 or not 1<=len(dice)<=allowed or any(type(d) is not int or not 1<=d<=6 for d in dice) or type(modifier) is not int:raise ValueError('inputs')
    for i in range(1,len(dice)):
        if band(sum(dice[:i])+modifier,hold,advance)=='advance':raise ValueError('excess roll')
    t=sum(dice)+modifier;result=band(t,hold,advance)
    return {'total':t,'band':result,'unused':allowed-len(dice),'advance_with_unused':result=='advance' and len(dice)<allowed}

def fixed_distribution(count,modifier,hold,advance):
    if type(count) is not int or not 1<=count<=6 or type(modifier) is not int:raise ValueError('inputs')
    c=Counter(band(sum(d)+modifier,hold,advance) for d in product(range(1,7),repeat=count))
    return {k:Fraction(c[k],6**count) for k in ('setback','hold','advance')}

"""Scoped calculations; no RNG or state mutation. See README and LICENSE-NOTICE.
English adaptation of https://github.com/massimilianobanini/divertoscopio/blob/4de7b730b691338e2d68f59a71c93e738847ff2d/adapters/fate-of-cthulhu/math/calculator.py
"""
from collections import Counter
from fractions import Fraction
from itertools import product
FACES=(-1,0,1)
OUTCOMES=("failure","tie","success","style")

def integer(x):
    if type(x) is not int: raise ValueError('Exact integer required')
    return x

def dice(values):
    values=tuple(values)
    if len(values)!=4 or any(type(v) is not int or v not in FACES for v in values): raise ValueError('Exactly four Fate dice required')
    return values

def category(margin):
    m=integer(margin)
    return OUTCOMES[0 if m<0 else 1 if m==0 else 2 if m<3 else 3]

def total(values,rating,modifier=0): return sum(dice(values))+integer(rating)+integer(modifier)

def resolve(values,rating,opposition,modifier=0):
    t=total(values,rating,modifier);m=t-integer(opposition)
    return {'total':t,'opposition':opposition,'margin':m,'outcome':category(m)}

def distribution(active=False):
    if type(active) is not bool: raise ValueError('active must be boolean')
    return dict(sorted(Counter(map(sum,product(FACES,repeat=8 if active else 4))).items()))

def probabilities(rating,opposition,modifier=0,active=False):
    delta=integer(rating)+integer(modifier)-integer(opposition);d=distribution(active);bins=dict.fromkeys(OUTCOMES,0)
    for score,count in d.items(): bins[category(score+delta)]+=count
    return {k:Fraction(v,sum(d.values())) for k,v in bins.items()}

"""Scoped calculations; no RNG or state mutation. See README and LICENSE-NOTICE.
English adaptation of https://github.com/massimilianobanini/divertoscopio/blob/4de7b730b691338e2d68f59a71c93e738847ff2d/adapters/pathfinder-2e-remaster/math/calculator.py
"""
from fractions import Fraction

def integer(x,name,lo=None,hi=None):
    if type(x) is not int or (lo is not None and x<lo) or (hi is not None and x>hi):raise ValueError(name)
    return x

def degree(die, mod, dc):
    integer(die,'d20',1,20);integer(mod,'modifier');integer(dc,'DC')
    diff=die+mod-dc
    base=3 if diff>=10 else 2 if diff>=0 else 0 if diff<=-10 else 1
    return max(0,min(3,base+(die==20)-(die==1)))

def map_penalty(prior,agile):
    integer(prior,'prior attacks',0)
    if type(agile) is not bool:raise ValueError('agile')
    return -min(prior,2)*(4 if agile else 5)

def check(die,mod,dc):
    integer(die,'d20',1,20);integer(mod,'modifier');integer(dc,'DC')
    return {'total':die+mod,'degree':degree(die,mod,dc)}

def attack_penalty(prior,agile):
    integer(prior,'prior attacks',0)
    if type(agile) is not bool:raise ValueError('agile')
    return map_penalty(prior,agile)

def distribution(mod,dc):
    counts=[0]*4
    for d in range(1,21):counts[check(d,mod,dc)['degree']]+=1
    return tuple(Fraction(x,20) for x in counts)

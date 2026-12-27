"""Scoped calculations; no RNG or state mutation. See README and LICENSE-NOTICE.
English adaptation of https://github.com/massimilianobanini/divertoscopio/blob/4de7b730b691338e2d68f59a71c93e738847ff2d/adapters/breathless-2e/math/calculator.py
"""
from fractions import Fraction
from math import prod
from dataclasses import dataclass
DICE=(4,6,8,10,12)

def die(n):
    if type(n) is not int or n not in DICE:raise ValueError('Invalid die')
    return n

def step(n,delta):
    die(n)
    if type(delta) is not int or delta not in (-1,0,1):raise ValueError('Invalid step')
    return DICE[max(0,min(4,DICE.index(n)+delta))]

def effective(n,position='standard'):
    die(n)
    if position in ('absolute','impossible'):return None
    if position not in ('good','standard','bad'):raise ValueError('Invalid position')
    return step(n,{'good':1,'standard':0,'bad':-1}[position])

def face(n,r):
    die(n)
    if type(r) is not int or not 1<=r<=n:raise ValueError('Invalid face')
    return r

def outcome(r):
    if type(r) is not int or not 1<=r<=12:raise ValueError('Invalid result')
    return 'failure' if r<=2 else 'limited' if r<=4 else 'full'

def distribution(dice):
    dice=tuple(map(die,dice))
    if not dice:raise ValueError('No dice')
    def cdf(t):return prod(Fraction(max(0,min(t,n)),n) for n in dice)
    return {r:cdf(r)-cdf(r-1) for r in range(1,max(dice)+1)}

def bands(dice):
    result={k:Fraction(0) for k in ('failure','limited','full')}
    for r,p in distribution(dice).items():result[outcome(r)]+=p
    return result

@dataclass(frozen=True)
class Participant:
    actor: str
    skill: str
    rating: int
    position: str='standard'
    grit: bool=False
    grit_available: bool=True

def check(participants,rolls,*,grit_policy=None):
    if grit_policy is not None:raise ValueError('Grit out of scope')
    ps=tuple(participants);rs=tuple(rolls)
    if not ps or len(ps)!=len(rs):raise ValueError('Participant and roll mismatch')
    if len({p.actor for p in ps})!=len(ps):raise ValueError('Duplicate actor')
    if any(not isinstance(p.actor,str) or not p.actor.strip() or not isinstance(p.skill,str) or not p.skill.strip() or type(p.grit) is not bool or type(p.grit_available) is not bool for p in ps):raise ValueError('Missing identity')
    changes=[]
    for p,r in zip(ps,rs):
        n=effective(p.rating,p.position)
        if n is None:raise ValueError('Automatic outcome: use resolve_position')
        if p.grit:raise ValueError('Grit interaction requires table confirmation; not automated')
        face(n,r)
        changes.append(dict(actor=p.actor,skill=p.skill,rolled_die=n,roll=r,old_rating=p.rating,new_rating=step(p.rating,-1),consume_grit=False))
    top=max(rs)
    return dict(result=top,outcome=outcome(top),changes=changes,shared_risk=len(ps)>1)

def resolve_position(position):
    if position=='absolute':return 'automatic_success'
    if position=='impossible':return 'not_possible'
    if position in ('good','standard','bad'):return 'roll_required'
    raise ValueError('Invalid position')

def luck(n,r):return {'failure':'trouble','limited':'twist','full':'fortune'}[outcome(face(n,r))]

def loot(n,r):
    band=outcome(face(n,r))
    return dict(outcome=band,new_rating=step(n,-1),found=band!='failure',consequence=band=='failure',item_rating=None)

def item_use(n,stressed,r):
    band=outcome(face(n,r))
    if type(stressed) is not bool:raise ValueError('Invalid stress flag')
    if band=='failure':
        if stressed or n==4:return dict(rating=None,stressed=stressed,status='depleted')
        return dict(rating=step(n,-1),stressed=False,status='active')
    return dict(rating=n,stressed=stressed or band=='limited',status='active')

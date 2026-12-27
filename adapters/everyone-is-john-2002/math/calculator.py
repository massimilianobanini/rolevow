"""Scoped calculations; no RNG or state mutation. See README and LICENSE-NOTICE.
English adaptation of https://github.com/massimilianobanini/divertoscopio/blob/4de7b730b691338e2d68f59a71c93e738847ff2d/adapters/everyone-is-john-2002/math/calculator.py
"""
from fractions import Fraction

def require(ok,msg):
    if not ok: raise ValueError(msg)

def integer(x,lo=0,hi=None): return type(x) is int and x>=lo and (hi is None or x<=hi)

def probability(skilled,spent):
    require(type(skilled) is bool and integer(spent),'skill/spend')
    return Fraction(min(6,7-(3 if skilled else 6)+spent),6)

def action(skilled,spent,available,face):
    require(type(skilled) is bool and integer(available) and integer(spent,0,available),'skill/spend')
    require(integer(face,1,6),'d6')
    threshold=3 if skilled else 6
    return {'success':face+spent>=threshold,'remaining':available-spent,'total':face+spent}

def auction(bids,balances,*,tie_winner=None):
    """Only already-revealed bids; the table supplies any tie-break winner."""
    require(type(bids) is dict and type(balances) is dict and set(bids)==set(balances) and len(bids)>=2,'voices')
    require(all(type(k) is str and k.strip() and integer(v) for k,v in balances.items()),'balances')
    require(all(v is None or integer(v,0,balances[k]) for k,v in bids.items()),'bids')
    positive={k:v for k,v in bids.items() if v is not None and v>0}
    if not positive:
        require(tie_winner is None,'unexpected tie-break')
        return {'status':'ruling_required','winner':None,'balances':dict(balances)}
    highest=max(positive.values()); top=tuple(k for k,v in positive.items() if v==highest)
    if len(top)>1 and tie_winner is None:return {'status':'tie_pending','eligible':top,'balances':dict(balances)}
    require((len(top)==1 and tie_winner is None) or (len(top)>1 and tie_winner in top),'tie-break')
    winner=top[0] if len(top)==1 else tie_winner; remaining=dict(balances);remaining[winner]-=highest
    return {'status':'resolved','winner':winner,'balances':remaining}

def score(rank,occurrences):
    require(integer(rank,1,3) and integer(occurrences),'score')
    return rank*occurrences

"""Original finite arithmetic helpers. No random generation or game state writes."""
from functools import lru_cache


def _int(v, lo, hi):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError('integer outside supported bounds')
    return v


def _inputs(values, bands):
    if not isinstance(values, (list, tuple)) or len(values)>12:
        raise ValueError('at most 12 values per exact search')
    vals=tuple(_int(v,1,1000) for v in values)
    if not isinstance(bands,(list,tuple)) or not 1<=len(bands)<=8:
        raise ValueError('explicit threshold/weight pairs required')
    rules=[]
    for pair in bands:
        if not isinstance(pair,(list,tuple)) or len(pair)!=2:
            raise ValueError('invalid threshold/weight pair')
        rules.append((_int(pair[0],1,12000),_int(pair[1],1,100)))
    if rules!=sorted(rules) or len({t for t,w in rules})!=len(rules):
        raise ValueError('strictly increasing unique thresholds required')
    if any(w>z for (_,w),(_,z) in zip(rules,rules[1:])):
        raise ValueError('weights must be nondecreasing')
    return vals,tuple(rules)


def evaluate_groups(values,bands,groups):
    """Indices are identities; repeated values are distinct items. No mutation."""
    vals,rules=_inputs(values,bands)
    if not isinstance(groups,(list,tuple)) or len(groups)>len(vals):
        raise ValueError('invalid groups')
    used=set(); details=[]
    for group in groups:
        if not isinstance(group,(list,tuple)) or not group:
            raise ValueError('empty group')
        ids=tuple(_int(i,0,len(vals)-1) for i in group)
        if len(set(ids))!=len(ids) or used.intersection(ids):
            raise ValueError('overlapping item identities')
        total=sum(vals[i] for i in ids)
        weight=max((w for t,w in rules if total>=t),default=0)
        if not weight:raise ValueError('group below minimum threshold')
        used.update(ids);details.append({'indices':list(ids),'sum':total,'weight':weight})
    return {'score':sum(g['weight'] for g in details),'groups':details,
            'unused':[i for i in range(len(vals)) if i not in used],
            'applied':False,'roll_generated':False}


def optimal_groups(values,bands):
    """Exact bounded subset DP; one deterministic optimum, not the player's choice."""
    vals,rules=_inputs(values,bands);n=len(vals);size=1<<n
    sums=[0]*size;weights=[0]*size
    for mask in range(1,size):
        bit=mask&-mask;sums[mask]=sums[mask^bit]+vals[bit.bit_length()-1]
        weights[mask]=max((w for t,w in rules if sums[mask]>=t),default=0)
    @lru_cache(None)
    def solve(mask):
        if not mask:return (0,0,())
        bit=mask&-mask;rest=mask^bit
        best=solve(rest);sub=rest
        while True:
            group=sub|bit;w=weights[group]
            if w:
                s,k,g=solve(mask^group)
                candidate=(s+w,k-group.bit_count(),(group,)+g)
                if candidate[:2]>best[:2]:best=candidate
            if not sub:break
            sub=(sub-1)&rest
        return best
    score,_,masks=solve(size-1)
    result=evaluate_groups(vals,rules,[[i for i in range(n) if m&(1<<i)] for m in masks])
    assert result['score']==score
    return {**result,'optimal':True,'selection_required':True}


def priority_view(scores,eligible):
    """Highest eligible balance; do not adjudicate ties or change state."""
    if not isinstance(scores,dict) or len(scores)>128 or any(not isinstance(k,str) or not k or len(k)>120 for k in scores):
        raise ValueError('invalid identities')
    if not isinstance(eligible,(list,tuple)) or any(not isinstance(k,str) or k not in scores for k in eligible) or len(set(eligible))!=len(eligible):
        raise ValueError('invalid eligibility')
    for v in scores.values():_int(v,0,1000000)
    live=[k for k in eligible if scores[k]>0]
    top=max((scores[k] for k in live),default=0)
    return {'maximum':top,'candidates':sorted(k for k in live if scores[k]==top),
            'applied':False,'tie_policy_required':len([k for k in live if scores[k]==top])>1}


def paired_comparison(first,second,*,sides,modifier,threshold):
    """Separate numerical comparison, face relation and equality; no rule inference."""
    _int(sides,2,1000);_int(first,1,sides);_int(second,1,sides)
    _int(modifier,-10000,10000);_int(threshold,-10000,10000)
    total=first+second+modifier
    return {'total':total,'comparison':(total>threshold)-(total<threshold),
            'face_relation':(first>second)-(first<second),'equal_faces':first==second,
            'applied':False,'roll_generated':False}

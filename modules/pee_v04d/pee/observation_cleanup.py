"""Remove obsolete geometry memories only when the affected location is re-observed.
Old checkpoints replay unchanged unless this new operation is explicitly used.
"""
from .positions import key

def clean(s,i):
    d=s['fog'][i];visible=set(d['visible'])
    for kind in ('walls','volumes','links'):
        mem=d.get(kind,{})
        for j,v in list(mem.items()):
            if j in s[kind]:continue
            if kind=='walls':
                p=v['a'];q=[a+b for a,b in zip(p,v['direction'])]
                if key(p) in visible or key(q) in visible:del mem[j]
            elif kind=='links':
                if key(v['a']) in visible and key(v['b']) in visible:del mem[j]
            else:
                v['cells']=[p for p in v['cells'] if key(p) not in visible]
                if not v['cells']:del mem[j]
    return True

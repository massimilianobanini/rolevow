"""Read-only helpers for already authorised player projections. No engine/state access."""
from hashlib import sha256
from .legacy import canonical


def visible_revision(view):
    return sha256(canonical(view).encode('utf-8')).hexdigest()[:12]


def known_floors(view):
    return sorted({c['at'][2] for c in view['cells']})


def preferred_floor(view):
    floors=known_floors(view)
    if not floors:
        raise ValueError('no observations')
    return next((a['at'][2] for a in view['actors'] if a['visibility']=='owned' and a['at'][2] in floors),floors[0])


def scale_label(view):
    g=view['grid']
    label='square cell side' if g['kind']=='square' else 'distance between adjacent hex centers'
    return f"{label}: {g['size']} {g['unit']} ({g['size_m']} m exact)"


def actor_number(view):
    # Local index in the current projection only; not an internal ID or a stable hidden identifier.
    return list(enumerate(view['actors'],1))


def display_label(value):
    """Translate legacy default labels at presentation only; never mutate replay data."""
    return {'terreno': 'terrain', 'parete': 'wall', 'ostacolo': 'obstacle',
            'Elemento': 'Element', 'Effetto noto': 'Known effect'}.get(value,value)

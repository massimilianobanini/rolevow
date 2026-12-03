"""Versioned PEE exchange schema (not UVTT). Player data only, no master metadata."""
from .legacy import canonical
from copy import deepcopy

def player(view):
    return canonical({'format':'PEE-player-view','schema':1,'view':deepcopy(view),'limits':'proiezione ultima osservazione; non backup e non formato VTT standard'})

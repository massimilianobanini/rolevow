"""Original prep suggestions, no changes to canon; not a GDR random table."""
from random import Random
from .legacy import seed_for

def query(s,name,a):
    if a.get('master') is not True:raise ValueError('solo Master')
    seed=a['seed'];event=a['event'];room=a['room']
    if type(seed) is not int or not isinstance(event,str) or room not in s['rooms']:raise ValueError('input')
    rng=Random(seed_for(seed,event+'|'+room))
    return {'room':room,'status':'proposal','detail':rng.choice(['tracce di un trasloco frettoloso','attrezzi lasciati in disordine','segni di una riparazione recente','eco irregolare']), 'opportunity':rng.choice(['riparo temporaneo','traccia da esaminare','materiale riutilizzabile','punto di osservazione']), 'complication':rng.choice(['accesso parzialmente ostruito','rumore intermittente','superficie instabile','visibilità ridotta'])}

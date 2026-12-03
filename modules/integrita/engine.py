"""Deterministic state journal, not a rules engine or authentication boundary."""
import copy
import hashlib
import json


def require(ok, message='stato o richiesta non validi'):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def word(value):
    return isinstance(value, str) and 0 < len(value) <= 256 and bool(value.strip())


def number(value):
    return type(value) is int and 0 <= value <= 10**12


class Journal:
    """Only a trusted Master/adapter may call commit. Never export private snapshots."""
    def __init__(self, campaign, system, actors, facts=None, turn=None):
        require(word(campaign) and word(system))
        require(isinstance(actors, dict) and actors)
        owners = set()
        for aid, actor in actors.items():
            require(word(aid) and isinstance(actor, dict))
            require(set(actor) == {'owner', 'label', 'resources'})
            require(word(actor['owner']) and actor['owner'] != '*' and word(actor['label']))
            owners.add(actor['owner'])
            require(isinstance(actor['resources'], dict))
            for key, resource in actor['resources'].items():
                require(word(key) and isinstance(resource, dict) and set(resource) == {'value', 'max'})
                require(number(resource['value']) and number(resource['max']) and resource['value'] <= resource['max'])
        require(turn is None or isinstance(turn, str) and turn in actors)
        self._owners = owners
        self._initial = copy.deepcopy({'campaign': campaign, 'system': system, 'actors': actors,
                                       'facts': {} if facts is None else facts, 'turn': turn})
        require(isinstance(self._initial['facts'], dict))
        for key, fact in self._initial['facts'].items():
            self._fact(key, fact)
        self._state = copy.deepcopy(self._initial)
        self._events = []
        self._receipts = {}

    def _fact(self, key, fact):
        require(word(key) and isinstance(fact, dict) and set(fact) == {'text', 'audience'})
        require(isinstance(fact['text'], str) and 0 < len(fact['text']) <= 8192)
        a = fact['audience']
        require(isinstance(a, list) and all(word(x) and (x == '*' or x in self._owners) for x in a))
        require(len(a) == len(set(a)) and ('*' not in a or a == ['*']))

    @property
    def revision(self):
        return len(self._events)

    def commit(self, event, *, authorized=False):
        require(authorized is True, 'serve una decisione autorizzata')
        require(isinstance(event, dict) and set(event) == {'id', 'base', 'kind', 'actor', 'owner', 'reason', 'changes'})
        require(word(event['id']) and number(event['base']) and word(event['reason']))
        require(event['kind'] in ('action', 'adjudication', 'correction'))
        require(isinstance(event['changes'], list) and 0 < len(event['changes']) <= 256)
        eid, fingerprint = event['id'], digest(event)
        if eid in self._receipts:
            old, rev = self._receipts[eid]
            require(old == fingerprint, 'ID gia usato per una richiesta diversa')
            return {'revision': rev, 'duplicate': True}
        require(event['base'] == self.revision, 'revisione superata')
        trial = copy.deepcopy(self._state)
        actor, owner = event['actor'], event['owner']
        if event['kind'] == 'action':
            require(isinstance(actor, str) and actor in trial['actors'] and trial['actors'][actor]['owner'] == owner)
            require(trial['turn'] is None or trial['turn'] == actor, 'non e il turno del personaggio')
        else:
            require(actor is None and owner is None)
        for change in event['changes']:
            require(isinstance(change, dict))
            op = change.get('op')
            if op == 'resource':
                require(set(change) == {'op', 'actor', 'key', 'delta'})
                a, k, d = change['actor'], change['key'], change['delta']
                require(isinstance(a, str) and a in trial['actors'] and isinstance(k, str))
                require(event['kind'] != 'action' or a == actor, 'risorsa di altro personaggio: serve adjudication')
                resources = trial['actors'][a]['resources']
                require(k in resources and type(d) is int and abs(d) <= 10**12)
                r = resources[k]
                require(0 <= r['value'] + d <= r['max'], 'risorsa insufficiente o oltre il massimo')
                r['value'] += d
            elif op == 'fact':
                require(event['kind'] != 'action' and set(change) == {'op', 'key', 'text', 'audience'})
                fact = {'text': change['text'], 'audience': change['audience']}
                self._fact(change['key'], fact)
                trial['facts'][change['key']] = copy.deepcopy(fact)
            elif op == 'turn':
                require(event['kind'] != 'action' and set(change) == {'op', 'actor'})
                a = change['actor']
                require(a is None or isinstance(a, str) and a in trial['actors'])
                trial['turn'] = a
            else:
                raise ValueError('modifica non supportata')
        self._state = trial
        self._events.append(copy.deepcopy(event))
        self._receipts[eid] = (fingerprint, self.revision)
        return {'revision': self.revision, 'duplicate': False}

    def player_view(self, owner):
        require(isinstance(owner, str) and owner in self._owners, 'destinatario non valido')
        s = self._state
        owned = {k: {'label': a['label'], 'resources': copy.deepcopy(a['resources'])}
                 for k, a in s['actors'].items() if a['owner'] == owner}
        facts = {k: f['text'] for k, f in s['facts'].items() if '*' in f['audience'] or owner in f['audience']}
        view = {'campaign': s['campaign'], 'system': s['system'], 'actors': owned,
                'facts': facts, 'your_turn': s['turn'] in owned if s['turn'] is not None else None}
        return {**view, 'visible_revision': digest(view)}

    def snapshot(self):
        data = copy.deepcopy({'schema': 1, 'initial': self._initial, 'events': self._events})
        return {'data': data, 'checksum': digest(data)}

    @classmethod
    def restore(cls, snapshot):
        require(isinstance(snapshot, dict) and set(snapshot) == {'data', 'checksum'})
        d = snapshot['data']
        require(digest(d) == snapshot['checksum'], 'salvataggio alterato o incompleto')
        require(isinstance(d, dict) and set(d) == {'schema', 'initial', 'events'} and type(d['schema']) is int and d['schema'] == 1)
        require(isinstance(d['initial'], dict) and set(d['initial']) == {'campaign', 'system', 'actors', 'facts', 'turn'})
        require(isinstance(d['events'], list))
        j = cls(**d['initial'])
        for event in d['events']:
            require(not j.commit(event, authorized=True)['duplicate'], 'evento duplicato nel salvataggio')
        return j

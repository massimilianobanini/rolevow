"""Deterministic state journal, not a rules engine or authentication boundary."""
import copy
import hashlib
import json
import re
import secrets

MAX_EVENTS = 4096
MAX_ENTRIES = 512
MAX_SNAPSHOT_BYTES = 8_000_000

def neutral_id(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", value) is not None


def require(ok, message='invalid state or request'):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def word(value):
    return isinstance(value, str) and 0 < len(value) <= 256 and bool(value.strip())


def number(value):
    return type(value) is int and 0 <= value <= 10**12


class Journal:
    """Only a trusted Master/adapter may call commit. Never export private snapshots."""
    def __init__(self, campaign, system, actors, facts=None, turn=None, *, revision_lock=None, clock=0, clock_unit=None, threads=None, conditions=None, rolls=None, knowledge=None):
        require(word(campaign) and word(system))
        require(isinstance(actors, dict) and 0 < len(actors) <= MAX_ENTRIES)
        require(revision_lock is None or isinstance(revision_lock, str) and re.fullmatch(r"[0-9a-f]{40}", revision_lock) is not None)
        require(number(clock) and (clock_unit is None and clock == 0 or word(clock_unit)))
        owners = set()
        for aid, actor in actors.items():
            require(word(aid) and isinstance(actor, dict))
            require(set(actor) == {'owner', 'label', 'resources'})
            require(word(actor['owner']) and actor['owner'] != '*' and word(actor['label']))
            owners.add(actor['owner'])
            require(isinstance(actor['resources'], dict) and len(actor['resources']) <= MAX_ENTRIES)
            for key, resource in actor['resources'].items():
                require(word(key) and isinstance(resource, dict) and set(resource) == {'value', 'max'})
                require(number(resource['value']) and number(resource['max']) and resource['value'] <= resource['max'])
        require(turn is None or isinstance(turn, str) and turn in actors)
        self._owners = owners
        self._initial = copy.deepcopy({'campaign': campaign, 'system': system, 'actors': actors,
                                       'facts': {} if facts is None else facts, 'turn': turn,
                                       'revision_lock': revision_lock, 'clock': clock, 'clock_unit':clock_unit,
                                       'threads': {} if threads is None else threads,
                                       'conditions': {} if conditions is None else conditions,
                                       'rolls': {} if rolls is None else rolls, 'knowledge':{} if knowledge is None else knowledge})
        require(isinstance(self._initial['facts'], dict) and len(self._initial['facts']) <= MAX_ENTRIES)
        for key, fact in self._initial['facts'].items():
            self._fact(key, fact)
        for key in ('threads', 'conditions', 'rolls','knowledge'):
            require(isinstance(self._initial[key], dict) and len(self._initial[key]) <= MAX_ENTRIES)
        for k, t in self._initial['threads'].items(): self._thread(k, t)
        for k, c in self._initial['conditions'].items(): self._condition(k, c, actors)
        for k, r in self._initial['rolls'].items(): self._roll(k, r, actors)
        for aid, ids in self._initial['knowledge'].items():
            require(aid in actors and isinstance(ids,list) and len(ids)<=MAX_ENTRIES and all(isinstance(k,str) and k in self._initial['facts'] for k in ids))
            require(len(set(ids))==len(ids))
        require(clock_unit is not None or not any(t['due'] is not None for t in self._initial['threads'].values()) and not any(c['expires'] is not None for c in self._initial['conditions'].values()))
        self._state = copy.deepcopy(self._initial)
        self._events = []
        self._receipts = {}
        self._snapshot_bytes = len(canonical({'schema':2,'initial':self._initial,'events':[]}))
        require(self._snapshot_bytes <= MAX_SNAPSHOT_BYTES, 'initial state too large')

    def _fact(self, key, fact, owners=None):
        require(word(key) and isinstance(fact, dict) and set(fact) == {'text', 'audience'})
        require(isinstance(fact['text'], str) and 0 < len(fact['text']) <= 8192)
        a = fact['audience']
        require(isinstance(a, list) and all(word(x) and (x == '*' or x in (self._owners if owners is None else owners)) for x in a))
        require(len(a) == len(set(a)) and ('*' not in a or a == ['*']))

    def _thread(self, key, t, owners=None):
        require(neutral_id(key) and isinstance(t, dict) and set(t) == {'text','audience','certainty','status','trigger','due'})
        self._fact(key, {k:t[k] for k in ('text','audience')}, owners)
        require(t['certainty'] in ('CANDIDATE','CANON') and t['status'] in ('ACTIVE','DORMANT','RESOLVED','DISCARDED'))
        require(t['certainty'] != 'CANON' or t['status'] != 'DISCARDED')
        require(t['trigger'] is None or word(t['trigger']))
        require(t['due'] is None or number(t['due']))

    def _condition(self, key, c, actors, owners=None):
        require(neutral_id(key) and isinstance(c, dict) and set(c) == {'actor','label','expires','active','audience'})
        require(isinstance(c['actor'], str) and c['actor'] in actors and word(c['label']))
        require(c['expires'] is None or number(c['expires']))
        require(type(c['active']) is bool)
        self._fact(key,{'text':c['label'],'audience':c['audience']},owners)

    def _roll(self, key, r, actors, owners=None):
        require(neutral_id(key) and isinstance(r, dict) and set(r) == {'actor','sides','results','source','audience'})
        require(isinstance(r['actor'], str) and r['actor'] in actors)
        require(type(r['sides']) is int and 2 <= r['sides'] <= 1000)
        require(isinstance(r['results'], list) and 1 <= len(r['results']) <= 100 and all(type(x) is int and 1 <= x <= r['sides'] for x in r['results']))
        require(r['source'] in ('PLAYER_REPORTED','OS_RANDOM'))
        self._fact(key, {'text':'roll','audience':r['audience']},owners)

    def due(self, *, authorized=False):
        """Suggestions only; nothing fires automatically."""
        require(authorized is True)
        s = self._state
        return {'threads': sorted(k for k,t in s['threads'].items() if t['status'] in ('ACTIVE','DORMANT') and t['due'] is not None and t['due'] <= s['clock']),
                'conditions': sorted(k for k,c in s['conditions'].items() if c['active'] and c['expires'] is not None and c['expires'] <= s['clock'])}

    def review_world_threads(self, thread_ids, *, authorized=False):
        """Private Master-only projection of selected threads; never execute triggers."""
        require(authorized is True, 'authorized Game Master required')
        require(type(thread_ids) in (tuple, list) and len(thread_ids) <= 32
                and all(neutral_id(k) for k in thread_ids), 'invalid selection')
        require(len(set(thread_ids)) == len(thread_ids), 'duplicate ID')
        s = self._state
        rows = []
        for key in thread_ids:
            t = s['threads'].get(key)
            if t is None:
                rows.append({'id': key, 'review': 'UNKNOWN'})
                continue
            if t['status'] in ('RESOLVED', 'DISCARDED'):
                review = 'CLOSED'
            elif t['certainty'] == 'CANDIDATE':
                review = 'REVIEW_CANDIDATE'
            elif t['due'] is not None and t['due'] > s['clock']:
                review = 'WAIT_TIME'
            elif t['trigger'] is not None:
                review = 'REVIEW_TRIGGER'
            elif t['due'] is None:
                review = 'UNSCHEDULED'
            else:
                review = 'REVIEW_DUE'
            rows.append({'id': key, 'review': review, 'thread': copy.deepcopy(t)})
        return {'clock': s['clock'], 'clock_unit': s['clock_unit'],
                'revision': self.revision, 'threads': rows}

    @property
    def revision(self):
        return len(self._events)

    def commit(self, event, *, authorized=False):
        return self._commit(event, authorized=authorized, allow_roll=False)

    def _commit(self, event, *, authorized=False, allow_roll=False, legacy_fact_update=False):
        require(authorized is True, 'an authorized decision is required')
        require(isinstance(event, dict) and set(event) == {'id', 'base', 'kind', 'actor', 'owner', 'reason', 'changes'})
        require(word(event['id']) and number(event['base']) and word(event['reason']))
        require(event['kind'] in ('action', 'adjudication', 'correction'))
        require(isinstance(event['changes'], list) and 0 < len(event['changes']) <= 256)
        require(allow_roll or not any(isinstance(c,dict) and c.get('op')=='roll' for c in event['changes']), 'use record_roll')
        payload = canonical(event)
        eid, fingerprint = event['id'], hashlib.sha256(payload).hexdigest()
        if eid in self._receipts:
            old, rev = self._receipts[eid]
            require(old == fingerprint, 'ID already used for a different request')
            return {'revision': rev, 'duplicate': True}
        require(event['base'] == self.revision, 'stale revision')
        event_bytes = len(payload) + bool(self._events)
        require(self._snapshot_bytes + event_bytes <= MAX_SNAPSHOT_BYTES, 'snapshot size limit')
        require(self.revision < MAX_EVENTS, 'journal limit: authorized checkpoint and migration required')
        # Copy-on-write: preserve atomicity without copying unrelated world state each turn.
        trial = self._state.copy()
        copied = set(); copied_actors = set(); owners = self._owners
        def mutable_map(key):
            if key not in copied:
                trial[key] = trial[key].copy(); copied.add(key)
            return trial[key]
        def mutable_resources(a):
            actors = mutable_map('actors')
            if a not in copied_actors:
                actors[a] = actors[a].copy()
                actors[a]['resources'] = actors[a]['resources'].copy()
                copied_actors.add(a)
            return actors[a]['resources']
        actor, owner = event['actor'], event['owner']
        if event['kind'] == 'action':
            require(isinstance(actor, str) and actor in trial['actors'] and trial['actors'][actor]['owner'] == owner)
            require(trial['turn'] is None or trial['turn'] == actor, "not this character's turn")
        else:
            require(actor is None and owner is None)
        for change in event['changes']:
            require(isinstance(change, dict))
            op = change.get('op')
            if op == 'resource':
                require(set(change) == {'op', 'actor', 'key', 'delta'})
                a, k, d = change['actor'], change['key'], change['delta']
                require(isinstance(a, str) and a in trial['actors'] and isinstance(k, str))
                require(event['kind'] != 'action' or a == actor, "another character's resource requires adjudication")
                resources = mutable_resources(a)
                require(k in resources and type(d) is int and abs(d) <= 10**12)
                r = resources[k]
                require(0 <= r['value'] + d <= r['max'], 'resource insufficient or above maximum')
                resources[k] = {'value':r['value']+d,'max':r['max']}
            elif op == 'fact':
                require(event['kind'] != 'action' and set(change) == {'op', 'key', 'text', 'audience'})
                fact = {'text': change['text'], 'audience': change['audience']}
                self._fact(change['key'], fact, owners)
                old_fact=trial['facts'].get(change['key'])
                require(not old_fact or old_fact['text']==fact['text'] or event['kind']=='correction' or legacy_fact_update, 'canon change requires explicit correction')
                mutable_map('facts')[change['key']] = copy.deepcopy(fact)
            elif op == 'actor_add':
                require(event['kind'] != 'action' and set(change) == {'op','actor','value'})
                a,val=change['actor'],change['value']
                require(neutral_id(a) and a not in trial['actors'] and len(trial['actors']) < MAX_ENTRIES)
                require(isinstance(val,dict) and set(val)=={'owner','label','resources'} and word(val['owner']) and val['owner']!='*' and word(val['label']))
                require(isinstance(val['resources'],dict) and len(val['resources'])<=MAX_ENTRIES)
                for key,r in val['resources'].items():
                    require(word(key) and isinstance(r,dict) and set(r)=={'value','max'} and number(r['value']) and number(r['max']) and r['value']<=r['max'])
                if owners is self._owners: owners=set(owners)
                owners.add(val['owner']);mutable_map('actors')[a]=copy.deepcopy(val)
            elif op == 'resize':
                require(event['kind'] != 'action' and set(change) == {'op','actor','key','value','max'})
                a,k = change['actor'],change['key']
                require(isinstance(a,str) and a in trial['actors'] and word(k))
                require(number(change['value']) and number(change['max']) and change['value'] <= change['max'])
                resources = mutable_resources(a)
                require(k in resources or len(resources) < MAX_ENTRIES)
                resources[k] = {'value':change['value'],'max':change['max']}
            elif op == 'clock':
                require(event['kind'] != 'action' and set(change) == {'op','value'} and number(change['value']) and trial['clock_unit'] is not None)
                require(change['value'] >= trial['clock'] or event['kind'] == 'correction', 'nonmonotonic clock')
                trial['clock'] = change['value']
            elif op in ('thread','condition','roll'):
                require(event['kind'] != 'action' and set(change) == {'op','key','value'})
                k,val = change['key'],change['value']
                if op == 'thread':
                    self._thread(k,val,owners); require(val['due'] is None or trial['clock_unit'] is not None); old = trial['threads'].get(k)
                    require(not old or old['certainty'] != 'CANON' or val['certainty'] == 'CANON', 'canon cannot be downgraded')
                    require(not old or old['status'] != 'RESOLVED' or val['status'] == 'RESOLVED' or event['kind'] == 'correction', 'resolved thread')
                    if old and old['certainty'] == 'CANON' and old['text'] != val['text']:
                        require(event['kind'] == 'correction', 'explicit canon correction required')
                elif op == 'condition':
                    self._condition(k,val,trial['actors'],owners); require(val['expires'] is None or trial['clock_unit'] is not None)
                else:
                    self._roll(k,val,trial['actors'],owners)
                    require(k not in trial['rolls'], 'roll already recorded')
                mutable_map(op+'s')[k] = copy.deepcopy(val)
            elif op == 'knowledge':
                require(event['kind'] != 'action' and set(change) == {'op','actor','fact','known'})
                a,k=change['actor'],change['fact']; known=change['known']
                require(isinstance(a,str) and a in trial['actors'] and isinstance(k,str) and k in trial['facts'] and type(known) is bool)
                require(known or event['kind']=='correction', 'knowledge removal requires correction')
                audience=trial['facts'][k]['audience']
                require(not known or '*' in audience or trial['actors'][a]['owner'] in audience, 'fact not authorized for recipient')
                km=mutable_map('knowledge'); ids=set(km.get(a,[]))
                if known: ids.add(k)
                else: ids.discard(k)
                require(len(ids)<=MAX_ENTRIES)
                km[a]=sorted(ids)
            elif op == 'turn':
                require(event['kind'] != 'action' and set(change) == {'op', 'actor'})
                a = change['actor']
                require(a is None or isinstance(a, str) and a in trial['actors'])
                trial['turn'] = a
            else:
                raise ValueError('unsupported change')
        require(all(len(trial[k]) <= MAX_ENTRIES for k in copied if k != 'actors'))
        self._state = trial
        self._owners = owners
        self._snapshot_bytes += event_bytes
        self._events.append(copy.deepcopy(event))
        self._receipts[eid] = (fingerprint, self.revision)
        return {'revision': self.revision, 'duplicate': False}

    def record_roll(self, *, event_id, roll_id, actor, sides, count, source, audience, base, results=None, authorized=False, consent=False):
        """Trusted caller only; consent is a supplied fact, not authentication. No draw on retry."""
        require(authorized is True and consent is True, 'consent and authorization required')
        require(neutral_id(event_id) and neutral_id(roll_id) and isinstance(actor,str) and actor in self._state['actors'])
        require(number(base) and type(count) is int and 1 <= count <= 100 and type(sides) is int and 2 <= sides <= 1000)
        require(source in ('PLAYER_REPORTED','OS_RANDOM'))
        self._fact(roll_id,{'text':'roll','audience':audience})
        if source == 'PLAYER_REPORTED':
            require(isinstance(results,list) and len(results)==count and all(type(x) is int and 1 <= x <= sides for x in results))
        else: require(results is None, 'do not supply OS_RANDOM results')
        reason = 'roll recorded with declared source'
        def make_event(r):
            return {'id':event_id,'base':base,'kind':'adjudication','actor':None,'owner':None,'reason':reason,
                    'changes':[{'op':'roll','key':roll_id,'value':r}]}
        if event_id in self._receipts:
            existing = self._state['rolls'].get(roll_id)
            require(existing is not None, 'conflicting event ID')
            require(existing['actor']==actor and existing['sides']==sides and len(existing['results'])==count and existing['source']==source and existing['audience']==audience)
            require(source!='PLAYER_REPORTED' or existing['results']==results)
            # Preserve the committed reason when restoring a lawful snapshot made
            # by another localized edition of the same journal. The full event
            # fingerprint still verifies actor, base, payload and event identity.
            fingerprint, rev = self._receipts[event_id]
            require(type(rev) is int and 1 <= rev <= self.revision, 'inconsistent receipt')
            stored=self._events[rev-1]
            require(stored['id']==event_id and digest(stored)==fingerprint, 'inconsistent receipt')
            replay=make_event(existing)
            replay['reason']=stored['reason']
            receipt=self._commit(replay,authorized=True,allow_roll=True)
            return {**receipt,'roll':copy.deepcopy(existing)}
        require(roll_id not in self._state['rolls'] and base==self.revision, 'duplicate roll or stale revision')
        require(self.revision < MAX_EVENTS and len(self._state['rolls']) < MAX_ENTRIES, 'journal limit')
        # Reserve a conservative upper bound for the event before drawing; avoid a draw that cannot be recorded.
        template={'actor':actor,'sides':sides,'results':[sides]*count,'source':source,'audience':audience}
        require(self._snapshot_bytes + len(canonical(make_event(template)))+1 <= MAX_SNAPSHOT_BYTES, 'snapshot size limit')
        values=copy.deepcopy(results) if source=='PLAYER_REPORTED' else [secrets.randbelow(sides)+1 for _ in range(count)]
        r={**template,'results':values}
        receipt=self._commit(make_event(r),authorized=True,allow_roll=True)
        return {**receipt,'roll':copy.deepcopy(r)}

    def player_view(self, owner):
        require(isinstance(owner, str) and owner in self._owners, 'invalid recipient')
        s = self._state
        owned = {k: {'label': a['label'], 'resources': copy.deepcopy(a['resources'])}
                 for k, a in s['actors'].items() if a['owner'] == owner}
        facts = {k: f['text'] for k, f in s['facts'].items() if '*' in f['audience'] or owner in f['audience']}
        # Candidates, trigger metadata, hidden roll IDs and other actors' conditions are not exported.
        threads = {k:{'text':t['text'],'status':t['status']} for k,t in s['threads'].items()
                   if t['certainty']=='CANON' and ('*' in t['audience'] or owner in t['audience'])}
        conditions = {k:{'actor':c['actor'],'label':c['label']} for k,c in s['conditions'].items() if c['actor'] in owned and c['active'] and ('*' in c['audience'] or owner in c['audience'])}
        rolls = {k:{'actor':r['actor'],'sides':r['sides'],'results':copy.deepcopy(r['results']),'source':r['source']}
                 for k,r in s['rolls'].items() if r['actor'] in owned and ('*' in r['audience'] or owner in r['audience'])}
        view = {'campaign': s['campaign'], 'system': s['system'], 'actors': owned,
                'threads':threads, 'conditions':conditions, 'rolls':rolls,
                'pc_known':{a:[k for k in s['knowledge'].get(a,[]) if k in facts] for a in owned},
                'facts': facts, 'your_turn': s['turn'] in owned if s['turn'] is not None else None}
        return {**view, 'visible_revision': digest(view)}

    def decision_view(self, owner, actor, *, fact_ids=(), resource_keys=(), roll_ids=(), condition_ids=(), authorized=False):
        """Minimal in-character projection, not an authorization or semantic oracle.
        Caller establishes recipient, actor and relevant IDs. Absent and hidden
        records are omitted indistinguishably. Never call with untrusted scope.
        """
        require(authorized is True and isinstance(owner,str) and owner in self._owners
                and isinstance(actor,str) and actor in self._state['actors']
                and self._state['actors'][actor]['owner']==owner, 'invalid recipient')
        def selection(ids):
            require(type(ids) in (tuple,list) and len(ids)<=32 and all(word(k) for k in ids), 'invalid selection')
            require(len(set(ids))==len(ids), 'invalid selection')
            return sorted(ids)
        fact_ids,resource_keys,roll_ids,condition_ids = map(selection,(fact_ids,resource_keys,roll_ids,condition_ids))
        s=self._state
        def allowed(row):return '*' in row['audience'] or owner in row['audience']
        known=set(s['knowledge'].get(actor,[]))
        resources=s['actors'][actor]['resources']
        v={'actor':actor,'resources':{k:resources[k] for k in resource_keys if k in resources},
           'facts':{k:s['facts'][k]['text'] for k in fact_ids if k in known and k in s['facts'] and allowed(s['facts'][k])},
           'rolls':{k:{f:s['rolls'][k][f] for f in ('sides','results','source')} for k in roll_ids if k in s['rolls'] and s['rolls'][k]['actor']==actor and allowed(s['rolls'][k])},
           'conditions':{k:s['conditions'][k]['label'] for k in condition_ids if k in s['conditions'] and s['conditions'][k]['actor']==actor and s['conditions'][k]['active'] and allowed(s['conditions'][k])},
           'your_turn':None if s['turn'] is None else s['turn']==actor}
        return copy.deepcopy({**v,'visible_revision':digest(v)})

    def snapshot(self):
        data = copy.deepcopy({'schema': 2, 'initial': self._initial, 'events': self._events})
        return {'data': data, 'checksum': digest(data)}

    @classmethod
    def restore(cls, snapshot, *, expected_system=None, expected_revision_lock=None):
        require(isinstance(snapshot, dict) and set(snapshot) == {'data', 'checksum'})
        d = snapshot['data']
        require(len(canonical(d)) <= MAX_SNAPSHOT_BYTES, 'snapshot too large')
        require(digest(d) == snapshot['checksum'], 'snapshot altered or incomplete')
        require(isinstance(d, dict) and set(d) == {'schema', 'initial', 'events'} and type(d['schema']) is int and d['schema'] in (1,2))
        keys = {'campaign','system','actors','facts','turn'}
        if d['schema'] == 2: keys |= {'revision_lock','clock','clock_unit','threads','conditions','rolls','knowledge'}
        require(isinstance(d['initial'],dict) and set(d['initial']) == keys)
        require(isinstance(d['events'], list) and len(d['events']) <= MAX_EVENTS)
        j = cls(**d['initial'])
        require(expected_system is None or j._state['system'] == expected_system, 'incompatible ruleset')
        require(expected_revision_lock is None or j._state['revision_lock'] == expected_revision_lock, 'incompatible revision')
        for event in d['events']:
            if d['schema'] == 1: require(isinstance(event,dict) and isinstance(event.get('changes'),list) and all(isinstance(c,dict) and c.get('op') in ('resource','fact','turn') for c in event['changes']))
            require(not j._commit(event, authorized=True, allow_roll=d['schema']==2, legacy_fact_update=True)['duplicate'], 'duplicate event in snapshot')
        return j

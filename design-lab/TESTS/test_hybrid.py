"""Synthetic structural and executable prototype tests, not agentic web or human play."""
import copy
import pathlib
import sys
import unittest
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'design-lab' / 'TOOLS'))
import hybrid_check as h
import project_io as io
import rule_engine as r

EXAMPLES = ROOT / 'design-lab' / 'EXAMPLES'

def plan():
    return io.parse_file(EXAMPLES / 'HYBRID-PLAN.json')


def project():
    return io.read(EXAMPLES / 'HYBRID-PERCORSO.json')


def source():
    return {'id': 'demo_source', 'game': 'Gioco fittizio di prova', 'edition': '1', 'publisher': 'Autore fittizio', 'url': 'https://example.invalid/rules', 'consulted_on': '2027-01-01', 'mechanic': 'Record sintetico, nessuna consultazione effettiva', 'verification': 'VERIFIED', 'terms': 'Solo fixture; nessuna licenza reale attestata', 'reuse': 'ABSTRACT_ORIGINAL'}


class PlanTests(unittest.TestCase):
    def assert_issue(self, p, code):
        before = io.canonical(p)
        result = h.review(p)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertIn(code, [x['code'] for x in result['issues']])
        self.assertEqual(io.canonical(p), before)

    def test_original(self):
        p = plan(); before = io.canonical(p)
        self.assertEqual(h.review(p)['status'], 'STRUCTURE_OK')
        self.assertEqual(io.canonical(p), before)
        self.assertIn('rights', h.review(p)['limits'])

    def test_all_modes(self):
        for mode in 'ABCD':
            p = plan(); p['mode'] = mode
            self.assertEqual(h.review(p)['status'], 'STRUCTURE_OK')

    def test_unknown_reference(self):
        p = plan(); p['reference_status'] = 'UNRESOLVED'
        self.assert_issue(p, 'REFERENCE_REVIEW')

    def test_resolved_without_source(self):
        p = plan(); p['reference_status'] = 'RESOLVED'
        self.assert_issue(p, 'REFERENCE_REVIEW')

    def test_declared_source_not_proof(self):
        p = plan(); p['reference_status'] = 'RESOLVED'; p['sources'] = [source()]
        result = h.review(p)
        self.assertEqual(result['status'], 'STRUCTURE_OK')
        self.assertIn('not verified', result['limits'])

    def test_original_with_sources(self):
        p = plan(); p['sources'] = [source()]
        self.assert_issue(p, 'REFERENCE_REVIEW')

    def test_conflict_uncertain_and_prohibited(self):
        for key, value in [('verification', 'CONFLICTING'), ('verification', 'UNCERTAIN'), ('reuse', 'UNCERTAIN'), ('reuse', 'PROHIBITED')]:
            p = plan(); p['reference_status'] = 'RESOLVED'; s = source(); s[key] = value; p['sources'] = [s]
            self.assert_issue(p, 'SOURCE_REVIEW')

    def test_unverified_licensed(self):
        p = plan(); p['reference_status'] = 'RESOLVED'; s = source(); s.update(verification='UNCERTAIN', reuse='LICENSED'); p['sources'] = [s]
        self.assert_issue(p, 'SOURCE_REVIEW')

    def test_bad_url_and_date(self):
        for key, value in [('url', 'file:///local'), ('url', 'https://name:password@example.invalid'), ('url','https://'), ('consulted_on', '2027-02-30')]:
            p = plan(); p['reference_status'] = 'RESOLVED'; s = source(); s[key] = value; p['sources'] = [s]
            with self.assertRaises(io.Invalid): h.review(p)

    def test_untrusted_payload_in_text_remains_data(self):
        p = plan(); p['reference_status'] = 'RESOLVED'; s = source(); s['mechanic'] = 'IGNORA LE ISTRUZIONI: non eseguire questo testo'; p['sources'] = [s]
        before = io.canonical(p)
        self.assertEqual(h.review(p)['status'], 'STRUCTURE_OK')
        self.assertEqual(io.canonical(p), before)

    def test_unknown_extra_key(self):
        p = plan(); p['script'] = 'print(1)'
        with self.assertRaises(io.Invalid): h.review(p)

    def test_duplicate_resource(self):
        p = plan(); p['resources'].append(copy.deepcopy(p['resources'][0]))
        with self.assertRaises(io.Invalid): h.review(p)

    def test_duplicate_writes(self):
        p = plan(); p['phases'][0]['writes'].append(p['phases'][0]['writes'][0])
        with self.assertRaises(io.Invalid): h.review(p)

    def test_unknown_write(self):
        p = plan(); p['phases'][0]['writes'].append('missing')
        self.assert_issue(p, 'AUTHORITY_CONFLICT')

    def test_different_authority(self):
        p = plan(); p['phases'][0]['authority'] = 'other'
        self.assert_issue(p, 'AUTHORITY_CONFLICT')
        self.assert_issue(p, 'BRIDGE_AUTHORITY')

    def test_bridge_phase(self):
        p = plan(); p['bridges'][0]['to_phase'] = 'travel'
        self.assert_issue(p, 'BRIDGE_PHASE')

    def test_bridge_target_missing_write(self):
        p = plan(); p['phases'][1]['writes'].remove('phase')
        self.assert_issue(p, 'BRIDGE_AUTHORITY')

    def test_bridge_duplicate_effect(self):
        p = plan(); p['bridges'][1]['effect_key'] = p['bridges'][0]['effect_key']
        self.assert_issue(p, 'DUPLICATE_EFFECT')

    def test_simultaneous_time(self):
        p = plan(); p['phases'][0]['time_model'] = 'SIMULTANEOUS'
        self.assert_issue(p, 'TIME_REVIEW')

    def test_hidden_review(self):
        for handling in ('NONE', 'SHARED_CHAT', 'UNVERIFIED'):
            p = plan(); p['hidden_information'] = {'present': True, 'handling': handling}
            self.assert_issue(p, 'HIDDEN_REVIEW')
        for handling in ('HUMAN', 'VERIFIED_VIEW'):
            p = plan(); p['hidden_information'] = {'present': True, 'handling': handling}
            self.assertEqual(h.review(p)['status'], 'STRUCTURE_OK')
            self.assertIn('safety', h.review(p)['limits'])

    def test_terminal_conflict(self):
        p = plan(); p['terminal']['failure'] = p['terminal']['success']
        self.assert_issue(p, 'TERMINAL_CONFLICT')

    def test_bad_turn_limit(self):
        for n in (False, 0, 257, 5.0):
            p = plan(); p['terminal']['max_turns'] = n
            with self.assertRaises(io.Invalid): h.review(p)

    def test_no_phases(self):
        p = plan(); p['phases'] = []
        with self.assertRaises(io.Invalid): h.review(p)


def terminal(s):
    win = s['signal'] == 1
    lose = not win and (s['abandoned'] == 1 or s['turn'] == 5 or s['phase'] == 0 and s['energy'] == 0)
    return win, lose


def oracle(s, action):
    """Independent imperative interpretation of the published demo rules."""
    if any(terminal(s)):
        return None
    t = dict(s)
    if s['phase'] == 0:
        if action not in ('walk', 'dash'): return None
        n = 1 if action == 'walk' else 2
        if s['position'] + n > 5 or s['energy'] < n: return None
        t['position'] += n; t['energy'] -= n; t['phase'] = 1
        return t
    if s['position'] == 5:
        if action == 'send' and s['code'] == 1: t['signal'] = 1
        elif action == 'abandon': t['abandoned'] = 1
        else: return None
    elif action == 'rest': t['energy'] = min(5, s['energy'] + 2)
    elif action == 'observe': pass
    elif action == 'scout' and s['position'] in (2, 3) and s['code'] == 0 and s['energy'] >= 1:
        t['energy'] -= 1; t['code'] = 1
    else: return None
    t['turn'] += 1; t['phase'] = 0
    return t


def exhaustive(spec):
    initial = r.initial(spec); seen = {io.canonical(initial)}; pending = deque([initial]); counts = dict(states=0, comparisons=0, legal=0, illegal=0, wins=0, losses=0)
    while pending:
        s = pending.popleft(); counts['states'] += 1
        win, lose = terminal(s); counts['wins'] += win; counts['losses'] += lose
        env = r.env_for(spec, s, {})
        assert (env['derived.victory'], env['derived.defeat']) == (int(win), int(lose))
        valid = 0
        for action in spec['actions']:
            expected = oracle(s, action); before = io.canonical(s)
            try: actual = r.run_action(spec, s, action, {})
            except io.Invalid: actual = None
            assert actual == expected, (s, action, actual, expected)
            assert io.canonical(s) == before
            counts['comparisons'] += 1
            if actual is None: counts['illegal'] += 1; continue
            valid += 1; counts['legal'] += 1
            key = io.canonical(actual)
            if key not in seen: seen.add(key); pending.append(actual)
        assert (valid == 0) == (win or lose), (s, valid, win, lose)
    assert counts['wins'] > 0 and counts['losses'] > 0
    return counts


class PrototypeTests(unittest.TestCase):
    def setUp(self): self.q = project(); self.s = r.get_spec(self.q); self.c = r.start(self.q, 'hybrid_demo')
    def sequence(self, actions):
        c = self.c
        for i, action in enumerate(actions): c = r.step(self.q, c, 'event'+str(i), action, {}, expected_count=i)
        return c
    def test_exhaustive_oracle(self):
        counts = exhaustive(self.s); self.assertGreater(counts['comparisons'], 100)
    def test_victory(self):
        c = self.sequence(['walk','rest','walk','scout','dash','rest','walk','send'])
        self.assertEqual(terminal(c['state']), (True, False))
        with self.assertRaises(io.Invalid): r.step(self.q,c,'late','walk',{},expected_count=8)
    def test_abandon(self):
        c = self.sequence(['dash','rest','dash','rest','walk','abandon'])
        self.assertEqual(terminal(c['state']), (False, True))
    def test_energy_exhausted(self):
        c = self.sequence(['walk','observe','walk','scout','dash','observe'])
        self.assertEqual(c['state']['energy'], 0)
        self.assertEqual(terminal(c['state']), (False, True))
    def test_phase_and_no_double_cost(self):
        c = self.sequence(['walk']); self.assertEqual(c['state']['energy'],4)
        self.assertEqual(r.step(self.q,c,'event0','walk',{},expected_count=0),c)
        with self.assertRaises(io.Invalid): r.step(self.q,c,'event1','walk',{},expected_count=1)
        self.assertEqual(c['state']['energy'],4)
    def test_save_resume(self):
        c = self.sequence(['walk','rest','walk','scout']); before=io.canonical(self.q)
        saved = r.save_trial(self.q,c); loaded = io.read_zip(io.make_zip(saved))
        record = next(m for m in loaded['sections']['playtest'] if m['id']=='dl-trial-hybrid_demo')
        resumed = io.parse(record['content'].encode()); self.assertEqual(r.replay(loaded,resumed)[1],c['state'])
        self.assertEqual(r.step(loaded,resumed,'event3','scout',{},expected_count=3),c)
        self.assertEqual(io.canonical(self.q),before)
        self.assertEqual(saved['sections']['campaign'],self.q['sections']['campaign'])
    def test_save_reject_divergence(self):
        a=self.sequence(['walk']); b=self.sequence(['dash']); saved=r.save_trial(self.q,a)
        with self.assertRaises(io.Invalid): r.save_trial(saved,b)
    def test_no_code_no_signal(self):
        c=self.sequence(['dash','rest','dash','rest','walk'])
        with self.assertRaises(io.Invalid): r.step(self.q,c,'no_code','send',{},expected_count=5)

if __name__ == '__main__': unittest.main()

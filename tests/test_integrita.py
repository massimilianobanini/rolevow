import copy
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'modules/integrita'))
from engine import Journal, digest


def init():
    return Journal('campagna', 'sistema/edizione', {
        'A': {'owner': 'uno', 'label': 'A', 'resources': {'hp': {'value': 10, 'max': 10}, 'uses': {'value': 3, 'max': 3}}},
        'B': {'owner': 'due', 'label': 'B', 'resources': {'hp': {'value': 10, 'max': 10}}},
    }, turn='A')


def event(j, changes, eid='e', kind='action', actor='A', owner='uno', base=None):
    return {'id': eid, 'base': j.revision if base is None else base, 'kind': kind,
            'actor': actor if kind == 'action' else None, 'owner': owner if kind == 'action' else None,
            'reason': 'esito verificato', 'changes': changes}


def resource(delta, actor='A', key='hp'):
    return {'op': 'resource', 'actor': actor, 'key': key, 'delta': delta}


class Integrity(unittest.TestCase):
    def test_receipt_and_restore(self):
        j = init(); e = event(j, [resource(-2)])
        self.assertFalse(j.commit(e, authorized=True)['duplicate'])
        self.assertTrue(j.commit(e, authorized=True)['duplicate'])
        k = Journal.restore(j.snapshot())
        self.assertEqual(k.snapshot(), j.snapshot())
        self.assertTrue(k.commit(e, authorized=True)['duplicate'])
        self.assertEqual(k.player_view('uno')['actors']['A']['resources']['hp']['value'], 8)
        with self.assertRaises(ValueError):
            k.commit({**e, 'reason': 'diverso'}, authorized=True)

    def test_reject_atomic(self):
        j = init(); before = j.snapshot()
        for changes in ([resource(-2), resource(-99)], [resource(1)], [resource(True)], [resource(-1,'B')],
                        [resource(-1, key='unknown')], [{'op':'unknown'}], [{'op':'turn','actor':'B'}],
                        [{'op':'fact','key':'s','text':'x','audience':['*']}], [resource(-10**13)]):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                j.commit(event(j, changes), authorized=True)
            self.assertEqual(j.snapshot(), before)
        for e, auth in [(event(j,[resource(-1)],owner='due'),True), (event(j,[resource(-1,'B')],actor='B',owner='due'),True),
                        (event(j,[resource(-1)],base=9),True),(event(j,[resource(-1)]),False)]:
            with self.assertRaises(ValueError): j.commit(e, authorized=auth)
            self.assertEqual(j.snapshot(), before)

    def test_authority_and_secrecy(self):
        j = init(); before = j.player_view('uno')
        e = event(j,[{'op':'fact','key':'SECRET','text':'hidden','audience':['due']},resource(-1,'B')],kind='adjudication')
        j.commit(e,authorized=True)
        self.assertEqual(j.player_view('uno'), before)
        self.assertEqual(j.player_view('due')['facts']['SECRET'],'hidden')
        j.commit(event(j,[{'op':'turn','actor':'B'}],eid='t',kind='adjudication'),authorized=True)
        self.assertFalse(j.player_view('uno')['your_turn'])
        self.assertTrue(j.player_view('due')['your_turn'])
        with self.assertRaises(ValueError): j.player_view('outsider')
        with self.assertRaises(ValueError): j.commit(event(j,[resource(-1)]),authorized=True)

    def test_corruption_and_mutation(self):
        j=init(); e=event(j,[resource(-1)]); j.commit(e,authorized=True); before=j.snapshot()
        e['changes'][0]['delta']=-9
        s=j.snapshot(); s['data']['events'][0]['changes'][0]['delta']=-2
        with self.assertRaises(ValueError): Journal.restore(s)
        d=copy.deepcopy(before['data']); d['events'].append(d['events'][0])
        with self.assertRaises(ValueError): Journal.restore({'data':d,'checksum':digest(d)})
        view=j.player_view('uno'); view['actors']['A']['resources']['hp']['value']=0
        self.assertEqual(j.snapshot(),before)

    def test_correction(self):
        j=init(); j.commit(event(j,[resource(-4)]),authorized=True)
        j.commit(event(j,[resource(2)],eid='correction',kind='correction'),authorized=True)
        self.assertEqual(j.player_view('uno')['actors']['A']['resources']['hp']['value'],8)
        self.assertEqual(j.revision,2)

    def test_random_sequences(self):
        for seed in range(20):
            rng=random.Random(seed); j=init(); hp=10
            for i in range(100):
                delta=rng.randint(-4,4); e=event(j,[resource(delta)],eid=f'{seed}-{i}')
                if 0<=hp+delta<=10:
                    j.commit(e,authorized=True); hp+=delta
                    self.assertTrue(j.commit(e,authorized=True)['duplicate'])
                else:
                    before=j.snapshot()
                    with self.assertRaises(ValueError): j.commit(e,authorized=True)
                    self.assertEqual(j.snapshot(),before)
                self.assertEqual(j.player_view('uno')['actors']['A']['resources']['hp']['value'],hp)
            self.assertEqual(Journal.restore(j.snapshot()).snapshot(),j.snapshot())

if __name__ == '__main__': unittest.main()

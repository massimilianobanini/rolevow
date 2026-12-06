"""Synthetic PEE regressions adapted from the public Italian smoke suite.
No external services, actual-play validation, or proprietary fixtures.
"""
import sys
import unittest
from pathlib import Path
from copy import deepcopy
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'modules/pee_v04d'))
from pee import SceneCombat
from pee.legacy import Dungeon
from pee import CombatSession, Engine, PlayerEngine, AltitudeEngine

class PEEParityTests(unittest.TestCase):
    def test_three_topologies_replay_secrecy_readonly(self):
        for kind in ('square','hex_pointy','hex_flat'):
            with self.subTest(kind=kind):
                scene = SceneCombat(kind=kind, size=1.5, unit='m')
                for x in range(3):
                    for y in range(3):
                        scene.apply(f'cell-{x}-{y}', 'cell_set', authorized=True, at=[x,y,0], height_m=0)
                scene.apply('actor', 'actor_set', authorized=True, id='A', label='Explorer', at=[1,1,0], height_m=0)
                scene.apply('obs', 'observe_precise', authorized=True, id='A')
                view = scene.query('view', observer='A')
                snap = scene.snapshot()
                self.assertEqual(snap, SceneCombat.restore(snap).snapshot())
                private = SceneCombat.restore(snap)
                private.apply('secret', 'actor_set', authorized=True, id='B', label='SECRET_SYNTHETIC', at=[2,2,0], height_m=8, grounded=False, modes=['fly'], secret=True)
                private.apply('obs2', 'observe_precise', authorized=True, id='A')
                self.assertEqual(private.query('view', observer='A'), view)
                before = deepcopy(view)
                data = private.query('player_json', observer='A')
                self.assertEqual(json.loads(data)['view'], before)
                self.assertEqual(private.query('view',observer='A'),before)
                self.assertNotIn('SECRET_SYNTHETIC', data)
                self.assertEqual(view, before)

    def test_legacy_replay_visibility_and_mode(self):
        d = Dungeon(7)
        d.apply('group', 'group', group='party')
        a = d.apply('expand', 'expand', room='R0', kind='hall', secret=True)
        self.assertEqual(d.apply('expand','expand',room='R0',kind='hall',secret=True),a)
        self.assertEqual(len(d.events),2)
        with self.assertRaises(ValueError):
            d.apply('discover','discover',group='party',door=a['door'])
        self.assertNotIn(a['room'], [r['id'] for r in d.view('party')['rooms']])
        d.apply('grid','mode',mode='grid')
        self.assertNotIn(a['room'], [r['id'] for r in d.view('party')['rooms']])
        self.assertEqual(d.snapshot(), Dungeon.restore(d.snapshot()).snapshot())
        d.apply('discover2','discover',group='party',door=a['door'],authorized=True)
        d.apply('move','move',group='party',door=a['door'])
        self.assertEqual(d.view('party')['current'],a['room'])


    def test_removed_graphics_queries_fail_closed(self):
        scene=SceneCombat(kind='square',size=1.5,unit='m')
        scene.apply('c','cell_set',authorized=True,at=[0,0,0],height_m=0)
        scene.apply('a','actor_set',authorized=True,id='A',label='Explorer',at=[0,0,0],height_m=0)
        scene.apply('o','observe_precise',authorized=True,id='A')
        before=scene.snapshot()
        session=CombatSession(before,master=True)
        for query in ('map','player_map','player_html','effect_map','effects_map','threat_map'):
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    scene.query(query,observer='A')
                with self.assertRaises(ValueError):
                    session.player_output('A',query,master=True)
                self.assertEqual(scene.snapshot(),before)
        for cls in (Engine,PlayerEngine,AltitudeEngine):
            instance=cls(7)
            before=instance.snapshot()
            for query in ('map','player_map','player_html'):
                with self.assertRaises(ValueError):
                    instance.query(query,group='party')
                self.assertEqual(instance.snapshot(),before)

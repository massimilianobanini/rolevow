"""Executable synthetic regressions. No real gameplay, claims or payments."""
from pathlib import Path
import copy
import json
import random
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"modules/pee_v04d"))
from pee import SceneCombat
from pee.grid_profiles import neighbors,measure
from pee.effect_shapes import Shape
from pee.player_html import render
from guarantee.manual_gate_v11 import decide_v11
from guarantee.manual_gate import decide

def make_scene(kind="square",n=4,**kw):
    s=SceneCombat(kind=kind,size=1.5,unit="m",**kw)
    for x in range(n):
        for y in range(n):
            s.apply(f"c{x}-{y}","cell_set",authorized=True,at=[x,y,0],height_m=0)
    s.apply("A","actor_set",authorized=True,id="A",label="Explorer",at=[1,1,0],height_m=0)
    return s
def move(to):
    return {"to":list(to),"height_m":0,"mode":"walk"}

class GeometryStress(unittest.TestCase):
    def test_random_paths_replay_atomic_3_topologies(self):
        for kind in ("square","hex_pointy","hex_flat"):
            for seed in range(12):
                rng=random.Random(seed);s=make_scene(kind)
                at=(1,1,0)
                for i in range(20):
                    target=rng.choice([p for p in neighbors(s.s["grid"],at) if 0<=p[0]<4 and 0<=p[1]<4])
                    args=dict(id="A",**move(target))
                    r=s.apply(f"m{i}","move",authorized=True,**args)
                    self.assertEqual(r["at"],list(target))
                    snap=s.snapshot()
                    self.assertEqual(s.apply(f"m{i}","move",authorized=True,**args),r)
                    with self.assertRaises(ValueError):
                        s.apply(f"m{i}","move",authorized=True,id="A",**move(at))
                    with self.assertRaises((ValueError,KeyError)):
                        s.apply(f"bad{i}","move",authorized=True,id="A",**move((99,99,0)))
                    self.assertEqual(s.snapshot(),snap)
                    at=target
                self.assertEqual(SceneCombat.restore(s.snapshot()).snapshot(),s.snapshot())

    def test_reaction_window_and_budget_no_double_debit(self):
        s=make_scene()
        s.apply("B","actor_set",authorized=True,id="B",label="Opponent",at=[0,1,0],height_m=0)
        s.apply("profile","combat_profile",authorized=True,ruleset="dnd2014",metric="grid_equal")
        s.apply("facts","combat_facts",authorized=True,id="B",reach_m=1.5,hostile_to=["A"],reaction_available=True,sees={"A":True})
        s.apply("budget","budget_set",authorized=True,id="A",allowance=3,turn="t1")
        args=dict(id="A",turn="t1",path=[move((2,1,0))])
        r=s.apply("interrupt","combat_move",authorized=True,**args)
        self.assertTrue(r["reaction_pending"])
        self.assertEqual(r["steps_completed"],0)
        self.assertEqual(r["remaining"],3)
        self.assertEqual(s.s["actors"]["A"]["at"],[1,1,0])
        before=s.snapshot()
        for op,params in [("budget_reset",dict(id="A",allowance=3,turn="t2")),("budget_move",args),("combat_move",args)]:
            with self.assertRaises(ValueError):
                s.apply("invalid-"+op,op,authorized=True,**params)
            self.assertEqual(s.snapshot(),before)
        s.apply("resolved","reaction_resolve",authorized=True,actor="A",decision="resume",receipt="table-outcome")
        done=s.apply("continue","combat_move",authorized=True,**args)
        self.assertEqual(done["remaining"],2)
        self.assertFalse(done["reaction_pending"])
        self.assertEqual(done["at"],[2,1,0])
        final=s.snapshot()
        self.assertEqual(s.apply("continue","combat_move",authorized=True,**args),done)
        self.assertEqual(s.snapshot(),final)
        self.assertEqual(SceneCombat.restore(final).snapshot(),final)

    def test_budget_atomic_on_late_invalid_step(self):
        s=make_scene()
        s.apply("budget","budget_set",authorized=True,id="A",allowance=1,turn="t1")
        before=s.snapshot()
        with self.assertRaises(ValueError):
            s.apply("bad","budget_move",authorized=True,id="A",turn="t1",path=[move((2,1,0)),move((3,1,0))])
        self.assertEqual(s.snapshot(),before)

    def test_effect_lifetime_secret_and_repeat(self):
        s=make_scene()
        s.apply("obs","observe_precise",authorized=True,id="A")
        baseline=s.query("view",observer="A")
        s.apply("effect","effect_add",authorized=True,id="SECRET_EFFECT_ID",owner="A",label="SECRET_EFFECT_LABEL",effect={"shape":"sphere","origin_m":[1.5,1.5,1],"radius_m":2},duration_ticks=2,secret=True)
        self.assertEqual(s.query("view",observer="A"),baseline)
        self.assertNotIn("SECRET_EFFECT",render(s.query("view",observer="A"),{}))
        with self.assertRaises(ValueError):
            s.query("effect_state")
        before=s.snapshot()
        with self.assertRaises(ValueError):
            s.apply("bad","effect_announce",authorized=True,id="SECRET_EFFECT_ID",observer="A")
        self.assertEqual(s.snapshot(),before)
        r=s.apply("turn","effect_turn",authorized=True,actor="A",turn="t1",trigger="start_turn")
        self.assertTrue(r)
        self.assertEqual(s.apply("turn","effect_turn",authorized=True,actor="A",turn="t1",trigger="start_turn"),r)
        with self.assertRaises(ValueError):
            s.apply("turn-again","effect_turn",authorized=True,actor="A",turn="t1",trigger="start_turn")
        self.assertEqual(s.apply("tick1","effect_advance",authorized=True,tick=1)["expired"],[])
        self.assertEqual(s.apply("tick2","effect_advance",authorized=True,tick=2)["expired"],["SECRET_EFFECT_ID"])
        self.assertEqual(s.query("view",observer="A"),baseline)
        self.assertEqual(SceneCombat.restore(s.snapshot()).snapshot(),s.snapshot())

    def test_sneak_without_profile_rejected(self):
        s=make_scene()
        with self.assertRaises(ValueError):
            s.query("sneak_preview",master=True,attacker="A",target="A")

    def test_malformed_snapshot_rejected(self):
        s=make_scene();snap=s.snapshot();d=json.loads(snap)
        d["state"]["actors"]["A"]["at"]=[3,3,0]
        with self.assertRaises(ValueError):SceneCombat.restore(json.dumps(d))
        d=json.loads(snap);d["events"].append(copy.deepcopy(d["events"][-1]))
        with self.assertRaises(ValueError):SceneCombat.restore(json.dumps(d))
        with self.assertRaises(ValueError):SceneCombat.restore('{"version":"x","version":"y"}')
        with self.assertRaises(ValueError):SceneCombat.restore('{"version":NaN}')

    def test_shapes_and_physical_units(self):
        specs=[({"shape":"sphere","origin_m":[0,0,0],"radius_m":2},(1,0,0),(3,0,0)),
               ({"shape":"circle","origin_m":[0,0,0],"radius_m":2},(1,0,0),(1,0,1)),
               ({"shape":"ring","origin_m":[0,0,0],"radius_m":3,"inner_radius_m":1},(2,0,0),(0,0,0)),
               ({"shape":"cube","origin_m":[0,0,0],"side_m":2},(0,0,0),(2,0,0)),
               ({"shape":"cone","origin_m":[0,0,0],"length_m":4,"angle_deg":60},(2,0,0),(0,3,0))]
        for spec,inside,outside in specs:
            sh=Shape(spec)
            self.assertTrue(sh.contains(inside),spec)
            self.assertFalse(sh.contains(outside),spec)
        s=make_scene()
        r=measure(s.s["grid"],(0,0,0),(2,0,0),0,4000)
        self.assertEqual(r["horizontal_m"],3)
        self.assertEqual(r["straight_m"],5)

class SyntheticGuaranteeStress(unittest.TestCase):
    def test_v11_50000_candidate_invariants(self):
        rng=random.Random(5103)
        for _ in range(50000):
            paid=rng.randrange(102);unpaid=rng.randrange(102)
            action=rng.choice(("QUALIFY","PAY"))
            net=rng.choice((99,100,101));gross=rng.choice((99,100,101,2000,10001,50000))
            eligible,route,duplicate,earlier,intake,quote,reserved=(rng.random()<p for p in (.95,.95,.05,.05,.8,.95,.5))
            result=decide_v11(action=action,paid_count=paid,unpaid_count=unpaid,net_cents=net,gross_cents=gross,eligible=eligible,route=route,duplicate=duplicate,earlier=earlier,intake=intake,quote=quote,reserved=reserved)
            if result in ("QUALIFY_READY","PAY_READY"):
                self.assertTrue(eligible and route and quote and not duplicate and not earlier)
                self.assertEqual(net,100);self.assertGreaterEqual(gross,100)
                self.assertLessEqual(paid+unpaid,100)
                if action=="QUALIFY":self.assertTrue(intake and not reserved and paid+unpaid<100)
                else:self.assertTrue(reserved and unpaid>0)
            if paid+unpaid>100 or duplicate:self.assertNotIn(result,("QUALIFY_READY","PAY_READY"))
    def test_legacy_impossible_month_fails_closed(self):
        for action in ("RESERVE","PAY"):
            for paid in range(0,2000,10):
                self.assertEqual(decide(action,paid,100,paid+1,100,100,100,True,True,False,False,True,True),"STOP_LEDGER")

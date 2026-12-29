"""Compare exact public upstream and localized technical utilities in isolated processes.
Synthetic fixtures, no network in the runner, no human gameplay or rule certification.
Run: python tests/compare_upstream.py --upstream /path/to/pinned/upstream
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations,product
from pathlib import Path
from unittest.mock import patch
import argparse,copy,json,random,subprocess,sys

ROOT=Path(__file__).resolve().parents[1]
UPSTREAM="8ed072ce214519282445ee142dae423632ce8727"

def worker(root):
    root=Path(root).resolve()
    for path in ("modules/integrita","design-lab/TOOLS"):
        sys.path.insert(0,str(root/path))
    from engine import Journal,digest
    from vault import pack,unpack,audit
    from math_lab import analyze,compose_pool,csv_result,Invalid
    from random_draw import draw,probability_at_least

    def normalized(x):
        # Normalize only these explicitly reviewed localized presentation strings;
        # all keys, numeric values and other outputs remain exact comparison.
        if isinstance(x,str):return {"Python random.Random; versione runtime rilevante":"Python random.Random; runtime version matters","azione ripetibile, delta costante, nessun altro costo; non prova un abuso nel gioco reale":"Repeatable action, constant delta, no other cost; does not establish an exploit in actual play","Stati di successo assorbenti; policy esplicita, nessuna scelta del PG inferita.":"Absorbing success states; explicit policy, no inferred PC decision.","Python random.Random; simulazione, non tiro live":"Python random.Random; simulation, not a live roll"}.get(x,x)
        if isinstance(x,Fraction):return str(x)
        if isinstance(x,dict):return {str(k):normalized(v) for k,v in x.items()}
        if isinstance(x,(tuple,list)):return [normalized(v) for v in x]
        return x
    maths=[]; oracle_count=0; invalid_count=0; csv_count=0
    def check(req,expected=None):
        nonlocal oracle_count
        result=analyze(req)
        if expected is not None:
            assert result["distribution"]==expected,(req,result)
            oracle_count+=1
        maths.append(normalized(result))
        return result

    # Exhaustive independent enumeration, not only agreement of two implementations.
    for n in range(1,5):
        for sides in (2,3,4,6):
            faces=list(product(range(1,sides+1),repeat=n))
            for k in range(1,n+1):
                for direction in ("high","low"):
                    c=Counter(sum(sorted(f,reverse=direction=="high")[:k]) for f in faces)
                    expected={x:Fraction(q,len(faces)) for x,q in c.items()}
                    req={"kind":"pool","groups":[{"n":n,"sides":sides,"keep":k,"direction":direction}],"target":k*(sides+1)//2,"quantiles":["0","1/2","1"],"detail":True}
                    check(req,expected)
    rng=random.Random(274)
    for _ in range(160):
        a,b=rng.choice((2,4,6,8,10,12,20)),rng.choice((2,4,6,8,10,12,20))
        bonus=rng.randrange(-5,6)
        c=Counter(x+y+bonus for x,y in product(range(1,a+1),range(1,b+1)))
        req={"kind":"pool","groups":[{"n":1,"sides":a},{"n":1,"sides":b}],"bonus":bonus,"target":rng.randrange(0,40),"detail":True}
        check(req,{x:Fraction(q,a*b) for x,q in c.items()})
    for sides in (2,3,4,6,8,10,12,20):
        for threshold in (1,2,sides):
            check({"kind":"pool","groups":[{"n":1,"sides":sides,"reroll_below":threshold}],"detail":True})
        for limit in (0,1,2,4,8):
            check({"kind":"pool","groups":[{"n":1,"sides":sides,"explode_limit":limit}],"detail":True})
    for s in range(1,17):
        q=Fraction(s,17)
        check({"kind":"mixture","outcomes":[{"weight":str(q),"constant":0},{"weight":str(1-q),"groups":[{"n":1,"sides":6}],"bonus":2}],"detail":True})
        check({"kind":"joint","outcomes":[{"p":str(q),"x":s,"y":-s},{"p":str(1-q),"x":0,"y":s}]})
        res=check({"kind":"sensitivity","groups":[{"n":1,"sides":20}],"targets":[5,10,15],"bonuses":[-2,0,2]})
        assert "target" in csv_result(res);csv_count+=1
    for steps in range(0,21):
        check({"kind":"policy","initial":"start","success":["win"],"steps":steps,"actions":{"start":{"try":[{"next":"start","p":"1/2","reward":-1},{"next":"win","p":"1/2","reward":2}]},"win":{"stay":[{"next":"win","p":1,"reward":0}]}},"policy":[{"start":"try"} for _ in range(steps)]})
    for req in (
        {"kind":"dice","n":2,"sides":6,"target":8},
        {"kind":"bands","dice":{"n":2,"sides":6},"thresholds":[4,8,12]},
        {"kind":"opposed","a":{"n":1,"sides":8},"b":{"n":1,"sides":6}},
        {"kind":"damage","dice":{"n":1,"sides":6},"hit":"2/3","armor":2},
        {"kind":"independent","probs":["1/3","1/2","2/3"],"k":2},
        {"kind":"conditional","initial":"a","success":["b"],"steps":5,"transitions":{"a":{"a":"1/2","b":"1/2"},"b":{"b":1}}},
        {"kind":"compare","a":{"n":1,"sides":6},"b":{"n":1,"sides":8},"targets":[2,4,6,8]},
        {"kind":"resource","initial":8,"delta":-3,"steps":6},
        {"kind":"monte_carlo","n":2,"sides":6,"target":8,"trials":2000,"seed":5},
    ):check(req)
    for req in (
        {"kind":"pool","groups":[{"n":2,"sides":6,"keep":3}]},
        {"kind":"pool","groups":[{"n":1,"sides":6,"reroll_below":2,"explode_limit":1}]},
        {"kind":"pool","groups":[{"n":30,"sides":100,"keep":15}]},
        {"kind":"pool","groups":[{"n":1,"sides":6}],"detail":1},
        {"kind":"mixture","outcomes":[{"weight":"1/2","constant":0}]},
        {"kind":"joint","outcomes":[{"p":"1/2","x":0,"y":0}]},
        {"kind":"dice","n":True,"sides":6,"target":4},
        {"kind":"unknown"},
    ):
        try:analyze(req)
        except (ValueError,TypeError,KeyError):invalid_count+=1
        else:raise AssertionError(req)

    # Every possible marked count in small finite pools compared with enumeration.
    probabilities=[]
    for total in range(0,11):
        for marked in range(total+1):
            for count in range(total+1):
                c=Counter(sum(i<marked for i in pick) for pick in combinations(range(total),count))
                n=sum(c.values())
                for threshold in range(count+2):
                    expected=Fraction(sum(v for k,v in c.items() if k>=threshold),n)
                    p=probability_at_least(total,marked,count,threshold)
                    assert p==expected,(total,marked,count,threshold)
                    probabilities.append(str(p))

    # Deterministic draw replay and separate actual OS randomness checks.
    draws=[];retries=0;live_items=0
    rng=random.Random(993)
    for i in range(240):
        pool=[f"T{n}" for n in range(2+i%19)]
        state={"pool":pool,"events":{}}
        before=copy.deepcopy(state)
        with patch("random_draw.secrets.randbelow",side_effect=rng.randrange):
            first=draw(state,"D1",1+i%len(pool),authorized=True,consent=True)
            assert state==before
            receipt=draw(first["state"],"D1",first["record"]["count"],authorized=True,consent=True)
            assert receipt["duplicate"] and receipt["record"]==first["record"]
            retries+=1
            rest=first["state"]["pool"]
            if rest:
                second=draw(first["state"],"D2",len(rest),authorized=True,consent=True)
                assert not second["state"]["pool"]
                assert set(first["record"]["selected"]).isdisjoint(second["record"]["selected"])
                assert set(first["record"]["selected"]+second["record"]["selected"])==set(pool)
            draws.append(first["record"])
    for i in range(500):
        pool=[f"L{n}" for n in range(5+i%46)]
        count=1+i%len(pool)
        state={"pool":pool,"events":{}}
        out=draw(state,"real",count,authorized=True,consent=True)
        selected=out["record"]["selected"]
        assert len(selected)==count==len(set(selected))
        assert set(selected).isdisjoint(out["state"]["pool"])
        assert set(selected+out["state"]["pool"])==set(pool)
        with patch("random_draw.secrets.randbelow") as mock:
            assert draw(out["state"],"real",count,authorized=True,consent=True)["duplicate"]
            mock.assert_not_called()
        live_items+=count;retries+=1

    # Synthetic campaign sequences; check state, retry, rollback and privacy.
    campaigns=[];tx=0;rejected=0;restores=0
    def actor(i):return {"owner":f"owner{i}","label":f"Actor{i}","resources":{"hp":{"value":10,"max":10}}}
    for seed in range(8):
        rng=random.Random(seed)
        j=Journal(f"campaign{seed}","original",{f"A{i}":actor(i) for i in range(20)},clock_unit="minutes",revision_lock="a"*40)
        expected={f"A{i}":10 for i in range(20)}
        v0=j.player_view("owner0")
        for i in range(200):
            a=f"A{rng.randrange(1,20)}";delta=rng.randint(-3,3)
            event={"id":f"E{i}","base":j.revision,"kind":"adjudication","actor":None,"owner":None,"reason":"synthetic fixture","changes":[{"op":"resource","actor":a,"key":"hp","delta":delta}]}
            if 0<=expected[a]+delta<=10:
                j.commit(event,authorized=True);expected[a]+=delta;tx+=1
                assert j.commit(event,authorized=True)["duplicate"];retries+=1
            else:
                snap=j.snapshot()
                try:j.commit(event,authorized=True)
                except ValueError:rejected+=1
                else:raise AssertionError("invalid resource committed")
                assert j.snapshot()==snap
            assert j.player_view("owner"+a[1:])["actors"][a]["resources"]["hp"]["value"]==expected[a]
            if i%50==49:
                snap=j.snapshot()
                j=unpack(pack(snap,authorized=True),authorized=True,expected_system="original",expected_revision_lock="a"*40)
                assert j.snapshot()==snap;restores+=1
        req=dict(event_id="reported",roll_id="R1",actor="A1",sides=6,count=2,source="PLAYER_REPORTED",audience=["owner1"],base=j.revision,results=[1,6],authorized=True,consent=True)
        roll=j.record_roll(**req)
        assert j.record_roll(**req)["duplicate"];retries+=1
        assert j.player_view("owner0")==v0
        assert "R1" not in j.player_view("owner2")["rolls"]
        report=audit(j.snapshot(),authorized=True)
        campaigns.append({"views":[j.player_view(f"owner{i}") for i in range(20)],"roll":roll,"counts":report["counts"],"revision":j.revision})
    print(json.dumps({"math":maths,"oracle_count":oracle_count,"invalid_math":invalid_count,"csv_count":csv_count,"probabilities":probabilities,"draws":draws,"live_items":live_items,"retries":retries,"transactions":tx,"rejected":rejected,"restores":restores,"campaigns":campaigns},sort_keys=True,allow_nan=False))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--upstream",type=Path)
    parser.add_argument("--worker",type=Path)
    args=parser.parse_args()
    if args.worker is not None:
        worker(args.worker);return
    if args.upstream is None:parser.error("--upstream required")
    upstream=args.upstream.resolve()
    sha=subprocess.check_output(["git","-C",str(upstream),"rev-parse","HEAD"],text=True).strip()
    if sha!=UPSTREAM:raise SystemExit("Incorrect upstream revision: "+sha)
    def run(root):
        return json.loads(subprocess.check_output([sys.executable,str(Path(__file__).resolve()),"--worker",str(root)],text=True,timeout=240))
    # Pin all 77 upstream adapter and quickstart blobs, independently of local hashes.
    audit=json.loads((ROOT/"parity/ADAPTER-V06-AUDIT.json").read_text())
    index=json.loads((ROOT/"library/RULES-INDEX.json").read_text())
    assert audit["current_upstream_commit"]==sha==index["source_commit"]
    source_rows={row["path"]:row for row in index["profiles"]}
    for row in audit["profiles"]:
        for name,key in (("ADAPTER.md","current_upstream_adapter"),("QUICKSTART.md","current_upstream_quickstart")):
            path=f'adapters/{row["id"]}/{name}'
            actual=subprocess.check_output(["git","-C",str(upstream),"rev-parse","HEAD:"+path],text=True).strip()
            assert actual==row[key],path
            if name=="ADAPTER.md":assert actual==source_rows[path]["upstream_git_blob"],path
            else:assert actual==source_rows[path.replace("QUICKSTART.md","ADAPTER.md")]["upstream_quickstart_git_blob"],path
    print("PASS 77 adapter + 77 quickstart upstream pins",flush=True)
    a=run(upstream);b=run(ROOT)
    for key in a:
        if a[key]!=b[key]:raise AssertionError("Cross-repository mismatch: "+key)
    print("PASS exact differential comparison against "+sha,flush=True)
    print("Math models:",len(b["math"]),"; independent enumeration:",b["oracle_count"],"; invalid math:",b["invalid_math"],"; CSV:",b["csv_count"])
    print("Finite-pool exact probability cases:",len(b["probabilities"]),"; deterministic draw fixtures:",len(b["draws"]),"; actual OS sequences per repo: 500; actual OS items per repo:",b["live_items"])
    print("Journal sequences per repo: 8 x 200; accepted transactions:",b["transactions"],"; rejected:",b["rejected"],"; archive restores:",b["restores"],"; total retry checks:",b["retries"])
    print("Synthetic utility equivalence only; not independent actual play.")
if __name__=="__main__":main()

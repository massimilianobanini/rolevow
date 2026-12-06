# DL-MATH-1 — technical specification

Non-mutating Python 3 standard-library utility: retrieve `TOOLS/math_lab.py` and `TOOLS/project_io.py` from the same revision. Calculations alone require neither jsonschema nor SCHEMAS; project validation needs both. See `TOOLS/README.md`. CLI: `python design-lab/TOOLS/math_lab.py request.json` (JSON up to 100 kB, JSON output, explicit errors). No execution of input formulas or code. Do not require the author to run the command. Exact fractions and approximate decimals; retain fractions for comparisons. No exponent or float probability inputs: use strings `1/2` or `0.5`, or integers 0/1. Maximum probability denominator 10^9.

| kind | Additional inputs | Result |
|---|---|---|
| dice | n, sides, target, bonus=0, mode=sum/max/min | distribution, success ≥ threshold, mean |
| bands | dice (n,sides,bonus?,mode?), thresholds | ordered interval probabilities, lower bound included |
| opposed | a,b (dice specifications) | strict win, tie, loss separately |
| damage | dice, hit, armor=0 | mean and distribution; miss=0; damage max(0,roll-armor); roll/hit independent |
| independent | probs (list), k | probability of at least k independent successes, possibly different probabilities |
| conditional | initial, success, steps, transitions | state distribution after N steps; probability of being in a success state |
| monte_carlo | n,sides,target,bonus?,mode?,trials?,seed? | estimate, n, seed, successes, nominal 95% Wilson interval, exact comparison |
| compare | a,b (dice specifications), targets | probabilities by threshold and B−A difference |
| resource | initial,delta,steps,cap? | constant-delta trajectory, first action blocked by insufficient resource, positive delta without cap indicator |

Dice: 1–30, sides 2–100, integer bonus ±10000. max/min keep only the highest/lowest, not keep-highest-k. No implicit criticals, exploding dice, rerolls or special rules. Integer thresholds. Independent challenges: 1–60 tests. Conditional challenges: at most 50 states, 60 steps, outgoing transition sum exactly 1 and common denominator at most 10^9. States may encode resources, difficulty or previous results; no automatic player decision; each decision policy must be formalized separately. To measure probability of reaching success within N steps, make success states absorbing; generally the result means being in a success state exactly at step N. Time phase can be encoded in state; no generic time-dependent transitions. Resources: constant delta, optional cap, no indirect costs, at most 10000 steps. Indicator does not prove multi-action exploits. Simulations: at most 200000 trials and 3 million rolls, nonnegative 64-bit integer seed, Python random.Random; report Python version for reproducibility. Wilson interval describes sampling uncertainty under independent Bernoulli assumptions, not model error. The lab does not use RC3 to simulate whole campaigns and does not guarantee balance.

Standalone example: `{"kind":"dice","n":2,"sides":6,"target":8}` yields exact success probability 5/12 and mean 7. Reproducible regressions in `TESTS/test_math_lab.py`. Export evidence using JSON and, if requested, flattened CSV with headings and model version: dedicated automated CSV generation deferred. No project data is modified.

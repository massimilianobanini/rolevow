# Session integrity — experimental V0.1

Purpose: check verifiable data without replacing RPG rules or narration. Do not load before the first playable choice. For quick preparation or narrative play without numeric state, Python is unnecessary. The Core holds the short contract; this page is only relevant when the module is needed.

## Authority and activation

Use `modules/integrita/engine.py` only if you can actually read and execute it. Start from confirmed facts, system/edition, stable IDs and explicit resource values and limits. Never invent initialization values. Migrate only suitable resources (non-negative integers with fixed maxima) and explicit facts; for those the journal becomes authoritative, not a second editable copy. Core/adapter state remains authoritative for unmigrated resources, progression, new entities, effects, duration and rules. V0.1 cannot change maxima or add characters after initialization: do not force an unsuitable model.

## Execution

- Before action: check intent, ownership, turn when applicable and rules against the adapter. Clarification does not generate an event.
- `Journal(campaign, system, actors, facts=None, turn=None)`: actors maps ID → owner, label, resources; each resource has integer value and max. facts maps ID → text, audience (list of recipients; ['*'] means all, [] GM only). Use neutral IDs; no secrets in visible labels.
- `commit(event, authorized=True)` is restricted to the trusted GM/adapter caller after the outcome is established. Event: id, base (revision), kind (action/adjudication/correction), actor, owner, reason, changes. Action checks ownership and turn, and can change only own resources; adjudication and correction require null actor and owner and can change other resources, turn and facts. Resource: op/resource, actor, key, delta. Fact: op/fact, key, text, audience. Turn: op/turn, actor (or null). Reactions/out-of-turn attacks are resolved by the adapter; use authorized adjudication where appropriate without inventing exceptions. Do not trust player-supplied parameters directly.
- Changes within an event are atomic: if one fails none apply. Same ID and same payload returns the receipt without repeating the effect; same ID with different payload or stale revision is rejected. Correct mistakes with a new authorized event and reason; never rewrite history or reroll valid dice.
- If an action affects PEE, check both states and record receipts; do not promise cross-engine atomicity. If one fails, do not blindly repeat the other or narrate an unreconciled result. PEE owns spatial state; adapter owns rules.
- `player_view(owner)` returns only owned resources, authorized facts and own-turn indication. Never expose global receipts, private snapshots, secret names or GM errors to players. Visible revision depends only on the view. The authorized flag is not authentication: a shared chat provides no access separation.
- `snapshot()` is a private backup with events, schema and checksum; `Journal.restore(snapshot)` checks checksum, schema and replay. The checksum detects accidental alteration; it is not a signature or proof of authenticity. Do not restore untrusted files without checking. A player view is not a backup. Distinguish an actually written file from copyable text.

## Limits and recovery

The journal does not verify factual truth, originality, balance, dice selection, official damage, rule correctness, durations, changing maxima, fractional resources or authentication. Do not claim the entire campaign is deterministic. Without Python, use a textual journal with confirmed facts, before/after values, event ID, outcome and pending decision; do not claim automated checks. Resolve conflicts by asking only for the decisive information and preserving valid actions. Do not interrupt the first scene with a technical menu.

Repeatable synthetic tests: `python -m unittest discover -s tests -p 'test_integrita.py' -v`. These are not ChatGPT sessions or complete RPG validation.

Source: [Divertoscopio V0.5 integrity contract](https://github.com/massimilianobanini/divertoscopio/blob/6e99a0c1b1680f2e65de934dc3cdc237a27ada51/modules/INTEGRITA.md). Internal path retained for compatibility; routing integration pending.

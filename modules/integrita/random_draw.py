"""Optional finite-pool RNG. Not a rules engine or authentication boundary."""
import copy
import math
import secrets
from fractions import Fraction

MAX_POOL = 512
MAX_EVENTS = 4096

def _require(ok, message):
    if not ok:
        raise ValueError(message)

def _id(value):
    return isinstance(value, str) and 0 < len(value) <= 128 and bool(value.strip())

def draw(state, event_id, count, *, authorized=False, consent=False):
    """Return a new adapter-owned state; caller atomically persists it before display.

    Each physical item has a unique opaque ID, even if its face/color repeats.
    Pass the current committed state on retry; never retry from stale state.
    No publication of private pool/order, and no caller-supplied RNG outcomes.
    """
    _require(authorized is True and consent is True, "authorization/consent required")
    _require(_id(event_id) and type(count) is int and 1 <= count <= MAX_POOL, "invalid request")
    _require(isinstance(state, dict) and set(state) == {"pool", "events"}, "invalid state")
    pool, events = state["pool"], state["events"]
    _require(isinstance(pool, list) and len(pool) <= MAX_POOL and all(_id(i) for i in pool), "invalid pool")
    _require(len(set(pool)) == len(pool), "duplicate item ID")
    _require(isinstance(events, dict) and len(events) <= MAX_EVENTS, "invalid event store")
    # Validate all receipts before a draw or retry. Past items may legitimately
    # reappear after an adapter-authorized reinsertion; do not infer their
    # current location or disallow reuse across different events.
    for key, record in events.items():
        _require(_id(key) and isinstance(record, dict) and set(record) == {"id", "count", "selected", "source"}, "invalid record")
        n, selected = record["count"], record["selected"]
        _require(record["id"] == key and type(n) is int and 1 <= n <= MAX_POOL and record["source"] == "OS_RANDOM", "invalid recorded draw")
        _require(isinstance(selected, list) and len(selected) == n and all(_id(i) for i in selected) and len(set(selected)) == n, "invalid recorded draw")
    if event_id in events:
        record = events[event_id]
        _require(record["count"] == count, "conflicting retry")
        return {"state": copy.deepcopy(state), "record": copy.deepcopy(record), "duplicate": True}
    _require(len(events) < MAX_EVENTS and count <= len(pool), "insufficient pool or event budget")
    remaining = list(pool)
    selected = [remaining.pop(secrets.randbelow(len(remaining))) for _ in range(count)]
    record = {"id": event_id, "count": count, "selected": selected, "source": "OS_RANDOM"}
    new_state = {"pool": remaining, "events": copy.deepcopy(events)}
    new_state["events"][event_id] = copy.deepcopy(record)
    return {"state": new_state, "record": copy.deepcopy(record), "duplicate": False}

def probability_at_least(total, marked, count, threshold):
    """Exact probability of at least threshold marked items, without replacement."""
    _require(all(type(x) is int for x in (total, marked, count, threshold)), "integer arguments required")
    _require(0 <= total <= MAX_POOL and 0 <= marked <= total and 0 <= count <= total and threshold >= 0, "invalid population")
    lo = max(threshold, 0, count - (total - marked))
    hi = min(marked, count)
    return Fraction(sum(math.comb(marked, k) * math.comb(total - marked, count - k)
                        for k in range(lo, hi + 1)), math.comb(total, count))

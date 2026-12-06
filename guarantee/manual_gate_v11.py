"""HISTORICAL REJECTED uncapped scenario; superseded 2026-12-06.
Do not use as active or candidate monetary policy. No I/O or payment authority.

Counts represent reconciled RoleVow qualified claims (not gross euro spend).
Legacy RV-TERMS-1.0 claims stay on their version-specific path.
Cross-brand duplicate and lawful payment route checks are supplied by a human.
"""
CAP = 100
NET_CENTS = 100

def decide_v11(*, action, paid_count, unpaid_count, net_cents, gross_cents,
               eligible, route, duplicate, earlier, intake, quote,
               reserved=False):
    """Return a synthetic decision. Fees never consume nominal claim slots."""
    counts = (paid_count, unpaid_count, net_cents, gross_cents)
    flags = (eligible, route, duplicate, earlier, intake, quote, reserved)
    if action not in ('QUALIFY', 'PAY') or any(type(x) is not int or x < 0 for x in counts) or any(type(x) is not bool for x in flags):
        return 'STOP_BAD_INPUT'
    if paid_count + unpaid_count > CAP:
        return 'STOP_LEDGER'
    if duplicate:
        return 'STOP_DUPLICATE'
    if earlier:
        return 'WAIT_FIFO'
    if not eligible:
        return 'STOP_ELIGIBILITY'
    if not route:
        return 'STOP_ROUTE'
    if not quote:
        return 'STOP_QUOTE'
    if net_cents != NET_CENTS:
        return 'STOP_NET'
    if gross_cents < NET_CENTS:
        return 'STOP_ROUTE_COST'
    if action == 'QUALIFY':
        if reserved:
            return 'STOP_ALREADY_QUALIFIED'
        if not intake:
            return 'STOP_CLOSED'
        if paid_count + unpaid_count >= CAP:
            return 'STOP_CAP'
        return 'QUALIFY_READY'
    if not reserved or unpaid_count == 0:
        return 'STOP_NO_QUALIFICATION'
    # Previously qualified claims remain payable after closure.
    return 'PAY_READY'

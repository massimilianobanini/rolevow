"""Optional read-only arithmetic checks of a caller-supplied numeric projection.
Not a rules engine, source validator, permission check, or character state store.
Only use authorized data after the active system/edition gate.
"""
import re

MAX_FIELDS = 128
MAX_CHECKS = 256
MAX_VALUE = 10**9


def _require(ok, msg):
    if not ok:
        raise ValueError(msg)


def _id(x):
    return isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', x) is not None


def _number(x):
    return type(x) is int and abs(x) <= MAX_VALUE


def _text(x):
    return isinstance(x, str) and 0 < len(x) <= 512 and bool(x.strip())


def check(sheet, contract, *, expected_system, expected_edition, authorized=False):
    """Check only supplied integer constraints; do not generate or mutate a sheet.

    Required fields define the projection, not the complete character sheet.
    A constraint is a linear interval, allowed-value set, exact multiset or nonzero count. Optional `when` makes
    it apply only if a field reaches a supplied threshold. The caller must
    establish provenance and applicability; flags are not authentication.
    """
    _require(authorized is True, 'authorized caller required')
    _require(isinstance(contract, dict) and set(contract) == {'system', 'edition', 'required', 'checks'}, 'invalid contract')
    _require(_id(expected_system) and _text(expected_edition), 'invalid expected identity')
    _require(contract['system'] == expected_system and contract['edition'] == expected_edition, 'system/edition mismatch')
    _require(isinstance(sheet, dict) and set(sheet) == {'system', 'edition', 'values'}, 'invalid sheet projection')
    _require(sheet['system'] == expected_system and sheet['edition'] == expected_edition, 'system/edition mismatch')
    required, checks, values = contract['required'], contract['checks'], sheet['values']
    _require(isinstance(required, list) and 0 < len(required) <= MAX_FIELDS and all(_id(x) for x in required), 'invalid required fields')
    fields = set(required)
    _require(len(fields) == len(required), 'duplicate field')
    _require(isinstance(values, dict) and set(values) <= fields, 'unknown projection field')
    _require(all(v is None or _number(v) for v in values.values()), 'invalid numeric value')
    _require(isinstance(checks, list) and 0 < len(checks) <= MAX_CHECKS, 'invalid checks')
    ids = set()
    results = []
    covered = set()
    for item in checks:
        common = {'id', 'basis', 'ref'}
        kinds = {'linear': {'terms', 'min', 'max'}, 'allowed': {'field', 'allowed'},
                 'distribution': {'fields', 'expected'}, 'count_nonzero': {'count_nonzero', 'target'}}
        _require(isinstance(item, dict), 'invalid check')
        keys = set(item) - {'when'}
        kind = next((k for k, v in kinds.items() if keys == common | v), None)
        _require(kind is not None, 'invalid check')
        cid = item['id']
        _require(_id(cid) and cid not in ids, 'invalid or duplicate check ID')
        ids.add(cid)
        _require(item['basis'] in ('TABLE_CONFIRMED', 'VERIFIED_RULE', 'AGREED_RULING') and _text(item['ref']), 'missing or unaccepted basis')
        record = {'id': cid, 'basis': item['basis'], 'ref': item['ref'], 'kind': kind}
        if kind == 'linear':
            terms, lo, hi = item['terms'], item['min'], item['max']
            _require(isinstance(terms, dict) and 0 < len(terms) <= MAX_FIELDS and set(terms) <= fields and all(_number(v) and v != 0 for v in terms.values()), 'invalid terms')
            _require((lo is None or _number(lo)) and (hi is None or _number(hi)) and (lo is not None or hi is not None) and (lo is None or hi is None or lo <= hi), 'invalid bounds')
            relevant = list(terms)
        elif kind == 'allowed':
            k, allowed = item['field'], item['allowed']
            _require(_id(k) and k in fields and isinstance(allowed, list) and 0 < len(allowed) <= MAX_FIELDS and all(_number(v) for v in allowed) and len(set(allowed)) == len(allowed), 'invalid allowed set')
            relevant = [k]
        elif kind == 'count_nonzero':
            inputs, target = item['count_nonzero'], item['target']
            _require(isinstance(inputs, list) and 0 < len(inputs) < MAX_FIELDS and all(_id(k) and k in fields for k in inputs) and len(set(inputs)) == len(inputs), 'invalid count inputs')
            _require(_id(target) and target in fields and target not in inputs, 'invalid count target')
            relevant = inputs + [target]
        else:
            relevant, expected = item['fields'], item['expected']
            _require(isinstance(relevant, list) and 0 < len(relevant) <= MAX_FIELDS and all(_id(k) and k in fields for k in relevant) and len(set(relevant)) == len(relevant), 'invalid distribution fields')
            _require(isinstance(expected, list) and len(expected) == len(relevant) and all(_number(v) for v in expected), 'invalid expected distribution')
        condition = item.get('when')
        if 'when' in item:
            _require(isinstance(condition, dict) and set(condition) == {'field', 'at_least'} and _id(condition['field']) and condition['field'] in fields and _number(condition['at_least']), 'invalid condition')
            v = values.get(condition['field'])
            if v is None:
                results.append(dict(record, status='MISSING', fields=[condition['field']]))
                continue
            if v < condition['at_least']:
                results.append(dict(record, status='NOT_APPLICABLE'))
                continue
        absent = sorted(k for k in relevant if values.get(k) is None)
        if absent:
            results.append(dict(record, status='MISSING', fields=absent))
            continue
        if kind == 'linear':
            total = sum(values[k] * coeff for k, coeff in terms.items())
            ok = (lo is None or total >= lo) and (hi is None or total <= hi)
            result = {'total': total, 'min': lo, 'max': hi}
        elif kind == 'allowed':
            ok = values[k] in allowed
            result = {'value': values[k], 'allowed': sorted(allowed)}
        elif kind == 'count_nonzero':
            actual = sum(values[k] != 0 for k in inputs)
            ok = values[target] == actual
            result = {'actual': values[target], 'expected': actual}
        else:
            actual = sorted(values[k] for k in relevant)
            ok = actual == sorted(expected)
            result = {'actual': actual, 'expected': sorted(expected)}
        covered.update(relevant)
        results.append(dict(record, status='PASS' if ok else 'FAIL', **result))
    missing = sorted(k for k in required if values.get(k) is None)
    unchecked = sorted(fields - covered - set(missing))
    if any(r['status'] == 'FAIL' for r in results):
        status = 'INCONSISTENT'
    elif missing or unchecked or any(r['status'] == 'MISSING' for r in results):
        status = 'INCOMPLETE'
    else:
        status = 'CONSISTENT_WITH_INPUT'
    return {'status': status, 'system': expected_system, 'edition': expected_edition,
            'missing': missing, 'unchecked': unchecked, 'checks': results,
            'scope': 'supplied numeric constraints only; no RAW, rights, or full-sheet certification'}


def complete_determined(sheet, contract, *, expected_system, expected_edition, authorized=False):
    """Propose missing values forced by a supplied, active constraint.

    This is bounded propagation, not a general constraint solver. It makes no
    choices, does not alter the inputs or persistent state, and never fills a
    field from another edition or from an unknown rule. Conflicting or invalid
    deductions reject the entire proposal. Sources are caller-attested.
    """
    args = dict(expected_system=expected_system, expected_edition=expected_edition,
                authorized=authorized)
    initial = check(sheet, contract, **args)
    values = dict(sheet['values'])
    proposed = {}
    def finish(status, review, conflicts=()):
        return {'status': status, 'system': expected_system, 'edition': expected_edition,
                'proposed': proposed if status != 'CONFLICT' else {},
                'review': review, 'conflicts': list(conflicts),
                'scope': 'bounded deductions from supplied numeric constraints only; no RAW, rights, or full-sheet certification'}
    if initial['status'] == 'INCONSISTENT':
        return finish('CONFLICT', initial, ['existing values violate supplied constraints'])
    for _ in range(len(contract['required'])):
        candidates = {}
        errors = []
        for item in contract['checks']:
            condition = item.get('when')
            if condition and (values.get(condition['field']) is None or
                              values[condition['field']] < condition['at_least']):
                continue
            missing = []
            value = None
            if 'terms' in item and item['min'] is not None and item['min'] == item['max']:
                terms = item['terms']
                missing = [k for k in terms if values.get(k) is None]
                if len(missing) != 1:
                    continue
                k = missing[0]
                remainder = item['min'] - sum(values[f] * a for f, a in terms.items() if f != k)
                value, rem = divmod(remainder, terms[k])
                if rem:
                    errors.append(item['id'] + ': no integer solution')
                    continue
            elif 'allowed' in item and len(item['allowed']) == 1:
                k = item['field']
                if values.get(k) is not None:
                    continue
                missing = [k]
                value = item['allowed'][0]
            elif 'count_nonzero' in item:
                k = item['target']
                if values.get(k) is not None or any(values.get(f) is None for f in item['count_nonzero']):
                    continue
                missing = [k]
                value = sum(values[f] != 0 for f in item['count_nonzero'])
            elif 'expected' in item:
                remaining = list(item['expected'])
                missing = [k for k in item['fields'] if values.get(k) is None]
                if len(missing) != 1:
                    continue
                k = missing[0]
                try:
                    for f in item['fields']:
                        if f != k:
                            remaining.remove(values[f])
                except ValueError:
                    errors.append(item['id'] + ': incompatible distribution')
                    continue
                value = remaining[0]
            else:
                continue
            if not _number(value):
                errors.append(item['id'] + ': deduction outside supported integer range')
                continue
            candidates.setdefault(missing[0], {}).setdefault(value, []).append(
                {'id': item['id'], 'basis': item['basis'], 'ref': item['ref']})
        for k, alternatives in candidates.items():
            if len(alternatives) != 1:
                errors.append(k + ': conflicting deductions')
        if errors:
            return finish('CONFLICT', initial, errors)
        if not candidates:
            break
        for k, alternatives in candidates.items():
            value, provenance = next(iter(alternatives.items()))
            values[k] = value
            proposed[k] = {'value': value, 'provenance': provenance}
        review = check(dict(sheet, values=values), contract, **args)
        if review['status'] == 'INCONSISTENT':
            return finish('CONFLICT', initial, [r['id'] for r in review['checks'] if r['status'] == 'FAIL'])
    review = check(dict(sheet, values=values), contract, **args)
    return finish('DETERMINED' if review['status'] == 'CONSISTENT_WITH_INPUT' else 'PARTIAL', review)


def review_creation(sheet, contract, requirements, details, *, expected_system,
                    expected_edition, expected_profile, authorized=False):
    """Review a caller-supplied creation checklist, not a ruleset or a state store.

    `requirements` identifies the creation profile and the applicable text fields,
    the scope of numeric checks, and any unresolved requirements. `details` is a
    read-only projection of the existing character. The caller establishes the
    completeness, provenance, permission and applicability of the checklist.
    READY_WITHIN_INPUT never certifies official rules or source rights.
    """
    _require(authorized is True, 'authorized caller required')
    _require(_id(expected_system) and _text(expected_edition) and _id(expected_profile), 'invalid expected identity')
    _require(isinstance(requirements, dict) and set(requirements) == {
        'system', 'edition', 'profile', 'text_fields', 'numeric_scope', 'unresolved'}, 'invalid creation requirements')
    _require((requirements['system'], requirements['edition'], requirements['profile']) ==
             (expected_system, expected_edition, expected_profile), 'creation identity mismatch')

    def basis_ok(item):
        return item['basis'] in ('TABLE_CONFIRMED', 'VERIFIED_RULE', 'AGREED_RULING') and _text(item['ref'])

    text_fields = requirements['text_fields']
    _require(isinstance(text_fields, list) and len(text_fields) <= MAX_FIELDS, 'invalid text fields')
    ids = set()
    field_reviews = []
    for item in text_fields:
        _require(isinstance(item, dict) and set(item) == {'id', 'basis', 'ref'} and
                 _id(item['id']) and item['id'] not in ids and basis_ok(item), 'invalid text field or basis')
        ids.add(item['id'])
    _require(isinstance(details, dict) and set(details) <= ids, 'unknown creation detail')
    _require(all(v is None or _text(v) for v in details.values()), 'invalid creation detail')
    for item in text_fields:
        field_reviews.append(dict(item, status='PRESENT' if details.get(item['id']) is not None else 'MISSING'))
    unresolved = requirements['unresolved']
    _require(isinstance(unresolved, list) and len(unresolved) <= MAX_FIELDS and
             all(_text(v) for v in unresolved) and len(set(unresolved)) == len(unresolved), 'invalid unresolved requirements')
    scope = requirements['numeric_scope']
    _require(isinstance(scope, dict) and set(scope) == {'kind', 'basis', 'ref'} and
             scope['kind'] in ('REQUIRED', 'NOT_APPLICABLE') and basis_ok(scope), 'invalid numeric scope')
    numeric = None
    if scope['kind'] == 'REQUIRED':
        numeric = check(sheet, contract, expected_system=expected_system,
                        expected_edition=expected_edition, authorized=authorized)
    else:
        _require(sheet is None and contract is None, 'numeric projection conflicts with declared scope')
        _require(bool(ids) or bool(unresolved), 'empty creation checklist')
    missing_text = sorted(r['id'] for r in field_reviews if r['status'] == 'MISSING')
    if numeric and numeric['status'] == 'INCONSISTENT':
        status = 'INCONSISTENT'
    elif missing_text or unresolved or (numeric and numeric['status'] != 'CONSISTENT_WITH_INPUT'):
        status = 'INCOMPLETE'
    else:
        status = 'READY_WITHIN_INPUT'
    return {'status': status, 'system': expected_system, 'edition': expected_edition,
            'profile': expected_profile, 'missing_text': missing_text, 'text_fields': field_reviews,
            'numeric_scope': dict(scope), 'numeric_review': numeric, 'unresolved': list(unresolved),
            'scope': 'supplied creation checklist only; presence is not semantic validation; no RAW, rights, or full-sheet certification'}

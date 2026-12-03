# RV-TERMS-1.1 activation gate — NOT ACTIVE

Operator decisions recorded 3 December 2026. Candidate [terms](TERMS-1.1-CANDIDATE.md) and [synthetic decision gate](manual_gate_v11.py) implement the approved rules; they do not activate or pay real claims.

## Required operational cutover

1. Reconcile private RoleVow and Divertoscopio ledgers without transferring private data to GitHub. Preserve legacy RV-TERMS-1.0 obligations and prior qualified counts. RoleVow capacity = 100 minus its qualified claims (paid + unpaid); separate Divertoscopio capacity. Cross-brand identity checks prevent second payment. Do not infer the ledger from stale public snapshots.
2. Use version-specific qualification/payment paths. Remove the monthly ceiling, host-only restriction and gross-lifetime cap only for newly applicable RV-TERMS-1.1 claims. Record net indemnity (100 cents) and actual/quoted transfer costs separately, without treating gross costs as qualified-capacity consumption. A group participant supplies their own evidence of real participation; no host-only rejection. Preserve manual adjudication, idempotency, timestamps, lawful routes, privacy and prior obligations. No automatic payout.
3. Modify the existing live English feedback form and private backend to the [single-form contract](../parity/FORMS-SPECIFICATION.md); preserve historical records. Review the actual live questions and branching, settings, notices and response destination before editing. Terms and privacy must match. See [candidate privacy notice](PRIVACY-1.1-CANDIDATE.md).
4. Perform synthetic end-to-end trials of feedback-only, solo claim, non-host claim, duplicate across brands, 100th/101st claim, fee above €20/€100 without loss of nominal capacity, closed programme with valid existing obligation, prior-version claim and payment failure. Verify no real payout and clean up synthetic records. Record actual test evidence. Test code is not a real backend.
5. Update README, BOOTSTRAP, START-HERE, player/master/feedback docs, landing/FAQ, all runtime references and regression tests to match the effective version. Retain the old terms pinned by commit; no prospective changes presented as already active.
6. Reconcile and publish aggregate status with actual verification date, no invented zero balances. Publish activation commit on main only once all required gates pass. Announce effective date and update status, terms and privacy together. Review legal and international payment obligations before material scale.

## Complaints form

Separate English reporting form deployed and tested on 3 December 2026: the operator's test submission was recorded at 12:47:09 Europe/Rome and the Apps Script notification arrived at 12:47:10. Drive metadata confirms public reader access to the form and private response spreadsheet. This proves the reporting path, not the monetary guarantee backend. Anonymous signed-out access was not independently exercised. The public respondent link is staged in the candidate; no private URLs or response contents are published.

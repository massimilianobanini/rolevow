# Negative Price Ultra-Guarantee — synthetic sandbox only

**Synthetic sandbox only: no real claims or payouts through this test code.** The actual Negative Price Ultra-Guarantee is active separately through the [official form](https://docs.google.com/forms/d/e/1FAIpQLSdBBYqPZkuFF0t1OeLhqHa8k2UKefT0HbHWXGabX4KDjyJuGw/viewform) and [terms](TERMS.md). This isolated test module models a single manual decision using fictional flags and integer euro cents. Parameters (not a public offer): 100 cents net, 2000 cents monthly gross, 10000 cents lifetime gross including binding commitments. One payment per person across the two brands, first-in-first-out review, only lawful verified routes, no automatic payout. A positive result means only that a synthetic input passed this model. It is not proof of eligibility, a reservation, a bank transfer, or an operational backend.

From the repository root run `python -m unittest discover -s tests -p "test_*.py" -v`. No personal data or external services are necessary. The live backend is separate from this sandbox; actual payout and cross-brand checks remain manual.

## Version 1.1 candidate

The operator approved separate €100 nominal funds, €1 net with additional operator-paid fees, eligibility for all qualified group participants and removal of the monthly limit. See [candidate terms](TERMS-1.1-CANDIDATE.md), [activation gate](ACTIVATION-1.1.md) and `manual_gate_v11.py` with `tests/test_guarantee_v11.py`. The existing sandbox remains for RV-TERMS-1.0. Neither sandbox authorizes live qualification or payment.

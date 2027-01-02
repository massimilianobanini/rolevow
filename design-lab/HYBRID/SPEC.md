# DL-HYBRID-PLAN-1 — optional declarative review
Passive project data, not game state. `hybrid_check.py review PLAN.json`: STRUCTURE_OK or REVIEW_REQUIRED. Valid shape does not establish sources, rights, consent, execution, safety or fun. No URL fetch or external code. JSON object: format DL-HYBRID-PLAN-1; mode A/B/C/D; reference_status ORIGINAL_ONLY/RESOLVED/UNRESOLVED; sources <=32; phases <=16; resources <=64; bridges <=32; terminal; hidden_information. ASCII IDs as Rule Engine, nonempty strings <=1000, no scripts.

- Source: id, game, edition, publisher, url (HTTP(S), no credentials), consulted_on YYYY-MM-DD, mechanic, verification VERIFIED/UNCERTAIN/CONFLICTING, terms, reuse ABSTRACT_ORIGINAL/LICENSED/UNCERTAIN/PROHIBITED. UNRESOLVED if no evidence, no invented URL. ORIGINAL_ONLY has no records; RESOLVED needs records. Verification and reuse are declarations, not clearance. Uncertain/prohibited requires review.
- Phase: id, authority, time_model SEQUENTIAL/SIMULTANEOUS, writes resource IDs. Resource: id, authority. Single authority; no conflicting writes. Simultaneous requires synchronization review.
- Bridge: id, from_phase, to_phase, resource, authority, effect_key. Distinct existing phases, destination writes under resource authority, unique effect identity. These are not applied events; real trial reuses IDs and receipts.
- Terminal: success, failure text, priority SUCCESS_FIRST/FAILURE_FIRST/MUTUALLY_EXCLUSIVE, max_turns integer 1–256. Behavior tested by existing Rule Engine, not this review.
- Hidden information: present boolean, handling NONE/HUMAN/VERIFIED_VIEW/SHARED_CHAT/UNVERIFIED. Hidden with shared chat, none or unverified requires review; verified view is a declaration, not access control.

Invalid shape raises error; conflict returns issues with codes/fields, no mutation. Use Project IO and isolated approved trial for behavior/replay; no second state, preload or dependency.

Adapted from [Divertoscopio public source](https://github.com/massimilianobanini/divertoscopio/blob/5e6f20e6f9c0dd43920753c89060973e3df1f5e6/design-lab/HYBRID/SPEC.md), Massimiliano Banini and contributors; English adaptation under applicable project licence, no third-party rights implied.

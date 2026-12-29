# RoleVow — public parity migration (staging only)

Canonical upstream: [Divertoscopio V0.5, 6e99a0c](https://github.com/massimilianobanini/divertoscopio/tree/6e99a0c1b1680f2e65de934dc3cdc237a27ada51). Initial RoleVow public baseline: [920858c](https://github.com/massimilianobanini/rolevow/tree/920858c70b6084b0d5cf31743012e34a90861455).

[UPSTREAM-MANIFEST.json](UPSTREAM-MANIFEST.json) enumerates 361 upstream public blobs, source SHA, target and migration status. A file present is not necessarily localized, integrated, licensed for intended distribution or validated. This is not a percentage of functional parity.

## Current candidate checkpoint — 3 December 2026

All 361 source blob SHAs checked against the pinned upstream tree; all 361 target paths exist after this checkpoint (including the original Italian GM kit PDF, copied by exact blob SHA). This measures inventory mapping, **not** functional parity. All 33 quickstarts and adapter entry paths are staged; the final four operational adapters are condensed English ports. Family & Mixed Age is separate. Design Lab option 6, game selection guide, source/reliability protocol and consolidated adapter notices are staged. Seven player/GM map presentation modules localized; persisted schema and event keys retained. Browser/real gameplay validation is not claimed.

**Remaining release gates:** source-by-source semantic and rights review including existing older runtime/library files, full English localization of the ten Brancalonia reference files and Italian GM kit (section index retained byte-for-byte; selective interpretation is not full translation), remaining PEE diagnostic strings and browser interaction verification, signed-out complaints form verification, English actual play, operational guarantee 1.1 cutover and reconciliation. The original PDF is optional reference only, never preloaded. Do not present candidate 1.1 terms as active. No change to main or live backend.

Manifest statuses at this checkpoint:
- existing-review-required: 40
- english-condensed-source-review-required: 50
- partial-optional-module-routing-staged: 2
- partial-catalog-and-quickstart-english-port: 3
- english-draft-staged-review-required: 3
- partial-quickstart-routing-staged: 1
- policy-candidate-operational-activation-blocked: 1
- english-staged-review-required: 170
- original-reference-staged-english-localization-pending: 12
- english-staged-routing-and-tests-pending: 3
- upstream-code-staged-localization-pending: 68
- english-renderer-staged-review-browser-pending: 7
- partial-english-synthetic-port-browser-pending: 1

The following entries are historical checkpoints; earlier pending counts and localization statements refer to their respective commits, not the current inventory.

## Verified technical checkpoint — 3 December 2026

At [4e43c01](https://github.com/massimilianobanini/rolevow/commit/4e43c0174944278f90005f8fed614647d13eff70), the candidate has 188 files (81 at the start of this work block). All 75 PEE Python blobs match the upstream blob SHA exactly. English PEE, EMP and integrity contracts and selective Core/Bootstrap routing are staged. Advanced player-facing renderer and errors require localization; do not activate unlocalized graphics as English-ready. Immediate text fallback. No geometry, effects, optional artifact protocols or tests preloaded for ordinary narrative play.

UX2/UX3 (23 hint occasions), Family & Mixed Age (four-file overlay), quickstart discovery and catalog are staged. Six English quickstarts: D&D 2014, D&D 2024, Daggerheart, Dread, Ten Candles, Alice Is Missing. The latter three are table/facilitator assistance only and have six translated documents each; no official solo simulation. 27 quickstarts still pending. Historical upstream support estimates 85/65/65 are not English measurements.

[Public Release Integrity](https://github.com/massimilianobanini/rolevow/actions/runs/47101925801): 127/127 tests passed; geometry tests cover synthetic legacy replay and secrecy plus three grid topologies, snapshot restoration and read-only rendering. [Landing checks](https://github.com/massimilianobanini/rolevow/actions/runs/47101925828) passed. Browser interaction tests of localized map controls, exhaustive source/rights reviews and independent English actual play remain pending.

The English complaints form has received a real synthetic submission and its notification; public responder link staged, private response/administrator URLs excluded. Signed-out access still to check. The new monetary policy is specified and tested in a synthetic gate, but live guarantee conditions/backend remain on the existing version; do not claim new terms are already active. Preserve prior obligations, privacy, separate funds and cross-brand duplicate prevention.

## Remaining work

1. Full English map renderer localization, browser checks, tactical/geometry tests and activation gates; do not rename persisted machine keys without a compatibility migration.
2. All 27 remaining quickstarts and adapter packages including local license/notice and evidence files, source/edition routing and relevant cultural materials. High-risk license modules (NC-SA, MÖRK BORG, Daggerheart) require scoped review; no general grant over third-party materials. Brancalonia V0.63 repertoire, section index and reader require selective access and localization checks. Do not copy private source material.
3. Full BOOTSTRAP/START-HERE/CORE/PLAYER/MASTER/runtime/protocol and library semantic diff, Design Lab, guide to choosing games, support registry, docs and landing. Preserve RoleVow branding, existing hosted transport boundaries, English presentation and already tested feedback/complaints routes.
4. Actual coordinated guarantee migration per guarantee/ACTIVATION-1.1.md: live form, backend, reconciled public aggregate register, terms/privacy, all runtime references and real synthetic E2E evidence; no retroactive narrowing.
5. Cross-links, language, license, privacy, no-preload, actual-play and independent review. Explicit release approval before main. No release-ready claim on the basis of static tests.

## Manifest checkpoint

204 upstream records remain marked pending (not yet ported or mapped); 40 existing-review-required. 75 upstream Python records are staged but localization pending. All other statuses describe partial/translated candidates, not completed independent validation. No file-count percentage is used as a readiness claim.

This document is migration status, not a runtime dependency. Do not load it during play.

## Follow-up — nine further English profiles

At commit [6af0845](https://github.com/massimilianobanini/rolevow/commit/6af08450f2b27535aa3df553400c45461e5a61f2), 51 additional upstream documents are staged: Call of Cthulhu, Cyberpunk RED, Draw Steel, Savage Worlds, Pasión de las Pasiones, Fiasco Classic, and three explicitly selected original alternatives (Heroic Tactics, Pulp Adventure with Exploding Dice, Passion and Betrayal). This follow-up supersedes earlier file/quickstart counts, not earlier verified test results. Total 15 of 33 quickstarts staged; 18 remain. Manifest pending count: 153. The historic source evidence is translated but current publisher policy and legal scope have not been independently revalidated. Do not equate static tests with actual play or permission. No change to active guarantee terms, main, or pre-gate loading.

## Follow-up — three Powered by Kids on Bikes profiles

At [44bc36f](https://github.com/massimilianobanini/rolevow/commit/44bc36f7005cac34a59b6a327500b50b10e4e398), 18 further upstream documents staged in English: Kids on Bikes (Deluxe 2018 / 1e), Kids on Brooms (2020), Teens in Space (2019). 18/33 quickstarts staged; 15 remain. 135 manifest records pending. The conditional modes require actual permitted rules/data; no automatic standalone play, age suitability or numerical support claim. Preserve edition boundaries, source/errata checks and shared authority. No change to live terms or main.

## Follow-up — three exploration profiles

At [41fa25e](https://github.com/massimilianobanini/rolevow/commit/41fa25e128cb56d56bd601b5a8bb5ede9986d30a), 18 further upstream documents staged in English: Numenera Discovery & Destiny 2018, original Symbaroum 1.1.0 and Four Against Darkness Classic rev4. 21/33 quickstarts staged; 12 remain. 117 manifest records pending. Preserve conditional mode, edition and source boundaries, resource accounting and original-versus-official map distinction. This port is not a new rights determination or actual-play validation. No change to active guarantee terms or main.

## Follow-up — five edition-sensitive profiles and local attributions

At [5e68c82](https://github.com/massimilianobanini/rolevow/commit/5e68c82df4678925227e87721328aef3874f9ed2), 31 further upstream documents staged in English: Lex Arcana Classic/V, L5R FFG 5e, Sine Requie Gold 2011, Blades in the Dark 2017 SRD and MÖRK BORG English 2019 classless core. 26/33 quickstarts staged; 7 remain. 86 manifest records pending. Blades attribution retained; MÖRK BORG rules and local/promotional notices staged, with RoleVow as the independent project's name. No new rights clearance, actual-play validation, or support percentage. No change to active guarantee terms or main.

## Follow-up — Dungeonslayers NC-SA modules

At [26a7a15](https://github.com/massimilianobanini/rolevow/commit/26a7a154c0a101a1330b3268b53b0e455583b61f), 12 further upstream documents staged in English: Dungeonslayers 3.5 EN 2009 and Dungeonslayers 4 EN 2012. 28/33 quickstarts staged; five remain. 74 manifest records pending. Local CC BY-NC-SA 3.0 DE notices, edition-specific source credits, rule distinctions and non-commercial scope are preserved. No new clearance or actual-play validation. The active guarantee and main remain unchanged. The general licence is not an override of NC-SA.

## Follow-up — 7th Sea extended procedures

At [7d7b907](https://github.com/massimilianobanini/rolevow/commit/7d7b907ac254afab2d1a78d84a1260440ed5d05d), seven further documents staged in English, including the historical extended Core 2e procedure (Hero creation, Raises, sequences, Hero/Danger Points, Wounds, Brutes, dueling, Stories, Corruption, Villain resources, maritime adventures and Sorcery). 29/33 quickstarts staged; four remain. 67 manifest records pending. The port retains conditional availability and requires rule-specific source validation and independent playtesting. No live guarantee change or main merge.

## CP33 current candidate
The earlier 361-file/33-route statement above is historical. Current upstream reference: `4de7b730b691338e2d68f59a71c93e738847ff2d`. See PROFILE-REGISTRY.json, ADAPTER-V06-AUDIT.json and the archived PRE-CP33 inventories. Current route count: 77 plus Family & Mixed Age overlay. Independent English actual play, full legal clearance and live Fast Boot evidence remain unvalidated.

## CP33 / CP10 local candidate — 27 December 2026
The current technical candidate targets 77 scoped game paths plus the separate Family & Mixed Age overlay. The preceding 33-profile checkpoints describe historical releases; do not read them as the current inventory. See the [current route index](../library/RULES-INDEX.json), [current support matrix](../SYSTEM-SUPPORT.md), and [MLA](../MAXIMUM-LAWFUL-ASSISTANCE.md). The latest owner approval, independent English gameplay, real cold-start timing, and format-specific rights clearance must not be inferred from prior releases or fixture results. The candidate is not yet a new public commit.

## CP34 SCI candidate
The current SCI upstream reference is `8ed072ce214519282445ee142dae423632ce8727`. The CP33 attribution above and in original localized files remains historical. Current index and audit pins describe local staging identity, not independent playtesting, legal clearance or external source verification. SCI references remain optional; the startup route is unchanged.

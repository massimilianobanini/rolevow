# RoleVow — System support and evidence status

> **V0.6 TECHNICAL PLAYTEST CANDIDATE — NOT INDEPENDENTLY PLAYTEST VALIDATED.**
> Single source of truth for RoleVow player-facing support estimates. The provisional reference values below are authorized for display, inherited from the [Divertoscopio support matrix](https://github.com/massimilianobanini/divertoscopio/blob/main/SYSTEM-SUPPORT.md) pinned at commit `6e99a0c1b1680f2e65de934dc3cdc237a27ada51` (3 December 2026), not derived from English-language measurements.

## Current English system matrix — 3 December 2026 (public technical playtest)

| System / edition | Provisional upstream support estimate | Independent English validation | State |
|---|---:|---|---|
| **D&D 5e 2014 (SRD 5.1)** | **85%** | **NOT EVALUATED** | Dedicated test adapter; English validation pending |
| **D&D 2024 (SRD 5.2.1)** | **65%** | **NOT EVALUATED** | Dedicated test adapter; English validation pending |
| **Daggerheart™ (unofficial experimental adapter, SRD 2.0)** | **65%** | **NOT EVALUATED** | Unofficial experimental test adapter; third-party source terms apply |
| **Dread (2005 / physical tower)** | **Table assistance** | **NOT EVALUATED** | Dedicated English candidate; no autonomous-play percentage |
| **Ten Candles (1e 2015)** | **Table assistance** | **NOT EVALUATED** | Dedicated English candidate; no autonomous-play percentage |
| **Alice Is Missing (2020 base)** | **Table assistance** | **NOT EVALUATED** | Dedicated English candidate; no autonomous-play percentage |
| **Call of Cthulhu (7th edition)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Cyberpunk RED (RED core and errata)** | **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Draw Steel (2025)** | **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Savage Worlds (Adventure Edition)** | **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Pasión de las Pasiones (Quickstart)** | **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Fiasco Classic (Classic dice edition)** | **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Heroic Tactics (Original)** | **Not evaluated** | **NOT EVALUATED** | Original experimental ruleset; no measured percentage |
| **Pulp Adventure with Exploding Dice (Original)** | **Not evaluated** | **NOT EVALUATED** | Original experimental ruleset; no measured percentage |
| **Passion and Betrayal (Original)** | **Not evaluated** | **NOT EVALUATED** | Original experimental ruleset; no measured percentage |
| **Kids on Bikes (Deluxe 2018 / 1e)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Kids on Brooms (2020)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Teens in Space (2019)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Numenera (Discovery & Destiny 2018)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Symbaroum (Original core 1.1.0)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Four Against Darkness (Classic rev4)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Lex Arcana (Classic or V Quickstarter (explicit choice))** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Legend of the Five Rings (FFG 5e 2018)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Sine Requie (Anno XIII Gold 2011)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Blades in the Dark (2017 base / SRD)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; applicable source licence; no measured percentage |
| **MÖRK BORG (English 2019 core, classless)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; applicable source licence; no measured percentage |
| **Dungeonslayers 3.5 (EN 2009, local NC-SA)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; non-commercial local licence; no measured percentage |
| **Dungeonslayers 4 (EN 2012, local NC-SA)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; non-commercial local licence; no measured percentage |
| **7th Sea (2e Core)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify Core prerequisites and permitted sources; no measured percentage |
| **Brancalonia (D&D 2014 overlay)** | **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; no measured percentage |
| **Mausritter (SRD / base)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; applicable source/local licence; no measured percentage |
| **Not the End (Original Italian / HexSys, local NC-SA)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; applicable source/local licence; no measured percentage |
| **The Yellow King (QuickShock GUMSHOE SRD v3)** | **Not evaluated** | **NOT EVALUATED** | Scoped experimental play; applicable source/local licence; no measured percentage |
| **Other tabletop RPG systems** | **NOT EVALUATED** | **NOT EVALUATED** | Unknown system discovery or table assistance; no invented dedicated adapter |

The percentages are internal, provisional reference estimates from the Italian project (adapters, stress tests and actual play); they have not been independently established for RoleVow. They are not measured English rules coverage, a probability of fun, a probability of a correct ruling, or guarantee eligibility.

## Runtime routing — one-time, after the user chooses a system

1. Use `BOOTSTRAP.md` alone before the intent gate. Never add the support notice to the immutable six-field PLAY NOW screen or preload it before the gate.
2. Identify the active system once chosen or defaulted. Applies to Play Now, Customize First, Customize in Depth, direct starts and relevant resumed games.
3. Read this table and show the short canonical callout once in the first useful post-selection response, then proceed directly to play or preparation.
4. For unknown systems, or if the estimate cannot be retrieved, say not evaluated; never invent a percentage or silently switch rulesets.
5. Repeat only if the active system changes, the user asks for the support status, or a new session requires a material system decision. For human Game Master assistance, use the support text without a Player label.

### Canonical Player-facing callout

> **Game Master → Player (OOC)**
>
> **RoleVow system support — [SYSTEM]**
>
> Current support estimate: **[X%]** (provisional reference from Divertoscopio).
>
> *Independent English gameplay validation: not yet evaluated. This is not a guarantee of rules accuracy or enjoyment.*

For table-assistance profiles, state **Table assistance**, not an autonomous-play percentage. For conditional profiles state **Conditional play / assistance**, name the missing prerequisite if any, and do not imply an available official engine. For playable profiles without an authorized estimate or genuinely unknown systems:

> **Game Master → Player (OOC)**
>
> **RoleVow system support — [SYSTEM]**
>
> Current support estimate: **Not evaluated.** No reference percentage is available.

Use plain Markdown blockquotes, not interactive controls. Keep the story outside the callout.

## Updating the estimate

The reference estimate may change after a documented upstream update or new adapter evidence. A distinct RoleVow-specific measured estimate requires a documented metric definition, a versioned test protocol, sample sizes and dates, representative independent English tests, failure counts, correction burden and reproducibility limits. Never silently relabel an upstream number as English evidence. A static regression test or this single technical playtest does not establish a percentage.

## Ownership and release control

Only this document maintains the numeric support matrix. README, router, Player/Master guidance, runtime and marketing should reference it rather than duplicate values. Review against [KNOWN-LIMITATIONS.md](KNOWN-LIMITATIONS.md), [LEGAL-CLAIMS.md](LEGAL-CLAIMS.md) and source/adapter evidence when changing the estimate. No change to release approval or monetary guarantee status follows from this display.

## Additional candidate routing

Family & Mixed Age is an optional post-system overlay, not a ruleset. See [catalog](CATALOGO-GDR.md) and [quickstart contract](SYSTEM-QUICKSTARTS.md). The upstream historical estimates are 85/65/65; other playable profiles may receive a conventional 65% only after actual technical and rights gates, explicit release approval, usable minimum state and verified fallback. Assisted profiles say table assistance/facilitation, not a solo percentage. Conditional profiles with missing prerequisite name that missing data. No independent English measurement inferred from upstream figures.

For Dread, Ten Candles and Alice Is Missing, show the assistance/facilitation mode rather than a numeric support score. Require the actual group and relevant physical materials or external channels; never claim official solo play. Use only the selected adapter and quickstart, plus EMP if pertinent.

For new candidates, preserve the declared mode in the catalog and selected quickstart. Table assistance is not solo play; Call of Cthulhu is conditional on actual permitted rules/data; the three original alternatives require explicit selection and are not conversions of commercial games. No new numeric estimate is authorized before the relevant release gates.

Kids on Bikes (Deluxe 2018 / 1e), Kids on Brooms (2020) and Teens in Space (2019) are separate editions and conditional profiles; do not import each other's dice bonuses, currencies or shared character authority. Verify the Teens in Space errata before using corrected difficulty values. A young fictional character or school setting does not determine the real user's age or suitability.

Numenera Discovery & Destiny 2018, original Symbaroum 1.1.0, and Four Against Darkness Classic rev4 remain conditional profiles. Do not mix editions, reconstruct protected catalogs, or treat original PEE geometry as official tables. The permitted source, minimum character state and actual resolution procedure govern readiness.

Lex Arcana requires explicit Classic/V selection before character creation and dice; Legend of the Five Rings uses the FFG fifth-edition symbolic dice, not d20; Sine Requie uses Gold 2011 and agreed Arcana source. Blades in the Dark is 2017 SRD only, not Deep Cuts or proprietary setting; MÖRK BORG is 2019 English classless core only. No declared support for other Borg games or solo variants. Preserve the local notices and check rights before release.

Dungeonslayers 3.5 EN 2009 and Dungeonslayers 4 EN 2012 are separate NC-SA modules. Explicit edition required if ambiguous; no cross-edition conversion without consent and verified mapping. The [NC policy](NON-COMMERCIAL-MODULES.md) and local notices apply; current rights and release scope still require review.

7th Sea uses second-edition Core, not 1e, 3e or Khitai. Load the extended PROCEDURE.md selectively after the gate for actual creation, Raise, sequence, duel, Wound, Story or ship questions; no full catalog or pre-gate reading.

All 33 upstream game profiles now have English candidate entry paths; Family & Mixed Age is a separate overlay. The four final adapters are condensed operational ports, not a fully validated line-by-line translation. Brancalonia has English companions for all 66 indexed cultural sections; the original Italian and unindexed specialist sources remain available for selective interpretation. Use current mode and source scope; no new numerical support claim without release gates.

## TUTOR-QUICKSTART-P0 — universal routing constraint
Every registered profile, discovered system and Family & Mixed Age overlay uses the post-gate CORE teaching contract: know, apply and proactively teach verified distinctive mechanics before decisions and within relevant windows. Experience changes guidance, not the ruleset. The active adapter's hook is a trigger reminder, not a new rules source. Modes, rights, percentages and material prerequisites remain unchanged. Do not load other adapters.

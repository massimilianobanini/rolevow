# RoleVow — System support and evidence status

> **V0.6 TECHNICAL PLAYTEST CANDIDATE — NOT INDEPENDENTLY PLAYTEST VALIDATED.**
> Single source of truth for RoleVow player-facing support estimates. The provisional reference values below are authorized for display, inherited from the [Divertoscopio support matrix](https://github.com/massimilianobanini/divertoscopio/blob/main/SYSTEM-SUPPORT.md) pinned at commit `6e99a0c1b1680f2e65de934dc3cdc237a27ada51` (3 December 2026), not derived from English-language measurements.

## Current English system matrix — 3 December 2026 (public technical playtest)

| System / edition | Provisional upstream support estimate | Independent English validation | State |
|---|---:|---|---|
| **D&D 5e 2014 (SRD 5.1)** | **85%** | **NOT EVALUATED** | Dedicated test adapter; English validation pending |
| **D&D 2024 (SRD 5.2.1)** | **65%** | **NOT EVALUATED** | Dedicated test adapter; English validation pending |
| **Daggerheart™ (unofficial experimental adapter, SRD 2.0)** | **65%** | **NOT EVALUATED** | Unofficial experimental test adapter; third-party source terms apply |
| **Dread (2005 / physical tower)** | **65%** — **Table assistance** | **NOT EVALUATED** | Dedicated English candidate; not an autonomous-play estimate |
| **Ten Candles (1e 2015)** | **65%** — **Table assistance** | **NOT EVALUATED** | Dedicated English candidate; not an autonomous-play estimate |
| **Alice Is Missing (2020 base)** | **65%** — **Table assistance** | **NOT EVALUATED** | Dedicated English candidate; not an autonomous-play estimate |
| **Call of Cthulhu (7th edition)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Cyberpunk RED (RED core and errata)** | **65%** — **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Draw Steel (2025)** | **65%** — **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Savage Worlds (Adventure Edition)** | **65%** — **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Pasión de las Pasiones (Quickstart)** | **65%** — **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Fiasco Classic (Classic dice edition)** | **65%** — **Table assistance** | **NOT EVALUATED** | No autonomous-play percentage |
| **Heroic Tactics (Original)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Original experimental ruleset; conventional reference only |
| **Pulp Adventure with Exploding Dice (Original)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Original experimental ruleset; conventional reference only |
| **Passion and Betrayal (Original)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Original experimental ruleset; conventional reference only |
| **Kids on Bikes (Deluxe 2018 / 1e)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Kids on Brooms (2020)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Teens in Space (2019)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Numenera (Discovery & Destiny 2018)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Symbaroum (Original core 1.1.0)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Four Against Darkness (Classic rev4)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Lex Arcana (Classic or V Quickstarter (explicit choice))** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Legend of the Five Rings (FFG 5e 2018)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Sine Requie (Anno XIII Gold 2011)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Blades in the Dark (2017 base / SRD)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; applicable source licence; conventional reference only |
| **MÖRK BORG (English 2019 core, classless)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; applicable source licence; conventional reference only |
| **Dungeonslayers 3.5 (EN 2009, local NC-SA)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; non-commercial local licence; conventional reference only |
| **Dungeonslayers 4 (EN 2012, local NC-SA)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; non-commercial local licence; conventional reference only |
| **7th Sea (2e Core)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify Core prerequisites and permitted sources; conventional reference only |
| **Brancalonia (D&D 2014 overlay)** | **65%** — **Conditional play / assistance** | **NOT EVALUATED** | Verify prerequisites and permitted sources; conventional reference only |
| **Mausritter (SRD / base)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; applicable source/local licence; conventional reference only |
| **Not the End (Original Italian / HexSys, local NC-SA)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; applicable source/local licence; conventional reference only |
| **The Yellow King (QuickShock GUMSHOE SRD v3)** | **65%** — scoped experimental profile | **NOT EVALUATED** | Scoped experimental play; applicable source/local licence; conventional reference only |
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

For table-assistance profiles, state **Table assistance** alongside the inherited conventional reference for that mode, never an autonomous-play percentage. For conditional profiles state **Conditional play / assistance** and name missing prerequisites. For physical, facilitation and alternative-only modes, name the mode and never imply autonomous play or an available official engine. For playable profiles without an authorized estimate or genuinely unknown systems:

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

Family & Mixed Age is an optional post-system overlay, not a ruleset. See [catalog](CATALOGO-GDR.md) and [quickstart contract](SYSTEM-QUICKSTARTS.md). The upstream conventional reference is 85% for D&D 2014 and 65% for each other registered public path; this applies only within that path’s existing mode. Assisted, physical, facilitation and alternative-only paths are not autonomous-play estimates. Family & Mixed Age inherits the base system and has no separate value. No number for unknown or unpublished systems; no extension of permission or prerequisites. Conditional profiles with missing prerequisite name that missing data. No independent English measurement inferred from upstream figures.

For Dread, Ten Candles and Alice Is Missing, show assistance/facilitation as the mode alongside the inherited conventional reference; it does not measure autonomous play. Require the actual group and relevant physical materials or external channels; never claim official solo play. Use only the selected adapter and quickstart, plus EMP if pertinent.

For new candidates, preserve the declared mode in the catalog and selected quickstart. Table assistance is not solo play; Call of Cthulhu is conditional on actual permitted rules/data; the three original alternatives require explicit selection and are not conversions of commercial games. No new measured English estimate or expansion of support is authorized before the relevant release gates.

Kids on Bikes (Deluxe 2018 / 1e), Kids on Brooms (2020) and Teens in Space (2019) are separate editions and conditional profiles; do not import each other's dice bonuses, currencies or shared character authority. Verify the Teens in Space errata before using corrected difficulty values. A young fictional character or school setting does not determine the real user's age or suitability.

Numenera Discovery & Destiny 2018, original Symbaroum 1.1.0, and Four Against Darkness Classic rev4 remain conditional profiles. Do not mix editions, reconstruct protected catalogs, or treat original PEE geometry as official tables. The permitted source, minimum character state and actual resolution procedure govern readiness.

Lex Arcana requires explicit Classic/V selection before character creation and dice; Legend of the Five Rings uses the FFG fifth-edition symbolic dice, not d20; Sine Requie uses Gold 2011 and agreed Arcana source. Blades in the Dark is 2017 SRD only, not Deep Cuts or proprietary setting; MÖRK BORG is 2019 English classless core only. No declared support for other Borg games or solo variants. Preserve the local notices and check rights before release.

Dungeonslayers 3.5 EN 2009 and Dungeonslayers 4 EN 2012 are separate NC-SA modules. Explicit edition required if ambiguous; no cross-edition conversion without consent and verified mapping. The [NC policy](NON-COMMERCIAL-MODULES.md) and local notices apply; current rights and release scope still require review.

7th Sea uses second-edition Core, not 1e, 3e or Khitai. Load the extended PROCEDURE.md selectively after the gate for actual creation, Raise, sequence, duel, Wound, Story or ship questions; no full catalog or pre-gate reading.

All 33 upstream game profiles now have English candidate entry paths; Family & Mixed Age is a separate overlay. The four final adapters are condensed operational ports, not a fully validated line-by-line translation. Brancalonia has English companions for all 66 indexed cultural sections; the original Italian and unindexed specialist sources remain available for selective interpretation. Use current mode and source scope; no new numerical support claim without release gates.

## TUTOR-QUICKSTART-P0 — universal routing constraint
Every registered profile, discovered system and Family & Mixed Age overlay uses the post-gate CORE teaching contract: know, apply and proactively teach verified distinctive mechanics before decisions and within relevant windows. Experience changes guidance, not the ruleset. The active adapter's hook is a trigger reminder, not a new rules source. Modes, rights and material prerequisites remain unchanged; reference percentages are conventional upstream values, not English measurements. Do not load other adapters.

V0.6 parity update: inherited conventional references are not English measurements. All 33 entries remain independently NOT EVALUATED; mode, rights and minimum state prevail. Other/unavailable systems retain no numeric estimate.

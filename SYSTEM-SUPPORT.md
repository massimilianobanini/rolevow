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
| **MÖRK BORG (English 2019 core, classless)** | **NOT EVALUATED** | **NOT EVALUATED** | Independent table assistance; no autonomous-play claim |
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

All 77 upstream game profiles now have English candidate entry paths; Family & Mixed Age is a separate overlay. The 44 new routes are independent table assistance, not autonomous play or a fully validated line-by-line translation. Brancalonia has English companions for all 66 indexed cultural sections; the original Italian and unindexed specialist sources remain available for selective interpretation. Use current mode and source scope; no new numerical support claim without release gates.

## TUTOR-QUICKSTART-P0 — universal routing constraint
Every registered profile, discovered system and Family & Mixed Age overlay uses the post-gate CORE teaching contract: know, apply and proactively teach verified distinctive mechanics before decisions and within relevant windows. Experience changes guidance, not the ruleset. The active adapter's hook is a trigger reminder, not a new rules source. Modes, rights and material prerequisites remain unchanged; reference percentages are conventional upstream values, not English measurements. Do not load other adapters.

V0.6 parity update: inherited conventional references are not English measurements. All 77 entries remain independently NOT EVALUATED; mode, rights and minimum state prevail. Other/unavailable systems retain no numeric estimate.

## Canonical route registry — CP33 parity candidate

All 77 entries are independently NOT EVALUATED. New independent-assistance routes have no numerical autonomous-play estimate. Existing conventional upstream estimates are not English measurements. Family & Mixed Age is an overlay, not a route. Never silently substitute a system or select assist-only routes for autonomous play.

| ID | Edition | Scope | Entry | File |
|---|---|---|---|---|
| dnd_2014 | D&D 2014 / SRD 5.1 | SRD | play | [ADAPTER.md](adapters/5e-srd51/ADAPTER.md) |
| dnd_2024 | D&D 2024 / SRD 5.2.1 | SRD | play | [ADAPTER.md](adapters/5e-srd521/ADAPTER.md) |
| daggerheart_srd20 | Daggerheart / SRD 2.0 | LEGACY | play | [ADAPTER.md](adapters/dh-srd20/ADAPTER.md) |
| blades-in-the-dark | Blades in the Dark / 2017 base / SRD | SRD | play | [ADAPTER.md](adapters/blades-in-the-dark/ADAPTER.md) |
| mork-borg | MÖRK BORG / English 2019 core, classless | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/mork-borg/ADAPTER.md) |
| mausritter | Mausritter / SRD / base | SRD | play | [ADAPTER.md](adapters/mausritter/ADAPTER.md) |
| dungeonslayers-35 | Dungeonslayers 3.5 / EN 2009, local NC-SA | NC_SA | play | [ADAPTER.md](adapters/dungeonslayers-35/ADAPTER.md) |
| dungeonslayers-4 | Dungeonslayers 4 / EN 2012, local NC-SA | NC_SA | play | [ADAPTER.md](adapters/dungeonslayers-4/ADAPTER.md) |
| not-the-end | Not the End / Original Italian / HexSys, local NC-SA | NC_SA | play | [ADAPTER.md](adapters/not-the-end/ADAPTER.md) |
| brancalonia-5e2014 | Brancalonia / D&D 2014 overlay | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/brancalonia-5e2014/ADAPTER.md) |
| four-against-darkness | Four Against Darkness / Classic rev4 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/four-against-darkness/ADAPTER.md) |
| dread-tower | Dread / 2005 / physical tower | ASSISTITO_FISICO | assist | [ADAPTER.md](adapters/dread-tower/ADAPTER.md) |
| ten-candles | Ten Candles / 1e 2015 | ASSISTITO_FISICO | assist | [ADAPTER.md](adapters/ten-candles/ADAPTER.md) |
| sine-requie | Sine Requie / Anno XIII Gold 2011 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/sine-requie/ADAPTER.md) |
| lex-arcana | Lex Arcana / Classic or V Quickstarter (explicit choice) | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/lex-arcana/ADAPTER.md) |
| l5r-5e-2018 | Legend of the Five Rings / FFG 5e 2018 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/l5r-5e-2018/ADAPTER.md) |
| fiasco-classic | Fiasco Classic / Classic dice edition | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/fiasco-classic/ADAPTER.md) |
| kids-on-bikes-1e | Kids on Bikes / Deluxe 2018 / 1e | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/kids-on-bikes-1e/ADAPTER.md) |
| kids-on-brooms-2020 | Kids on Brooms / 2020 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/kids-on-brooms-2020/ADAPTER.md) |
| teens-in-space-2019 | Teens in Space / 2019 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/teens-in-space-2019/ADAPTER.md) |
| alice-is-missing-2020 | Alice Is Missing / 2020 base | FACILITATORE | assist | [ADAPTER.md](adapters/alice-is-missing-2020/ADAPTER.md) |
| symbaroum-original | Symbaroum / Original core 1.1.0 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/symbaroum-original/ADAPTER.md) |
| numenera | Numenera / Discovery & Destiny 2018 | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/numenera/ADAPTER.md) |
| yellow-king-rpg | The Yellow King / QuickShock GUMSHOE SRD v3 | SRD | play | [ADAPTER.md](adapters/yellow-king-rpg/ADAPTER.md) |
| 7th-sea-2e | 7th Sea / 2e Core | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/7th-sea-2e/ADAPTER.md) |
| call-of-cthulhu-7e | Call of Cthulhu / 7th edition | INDIPENDENTE_ASSISTITO | conditional | [ADAPTER.md](adapters/call-of-cthulhu-7e/ADAPTER.md) |
| cyberpunk-red | Cyberpunk RED / RED core and errata | AUSILIO_ASSISTITO | assist | [ADAPTER.md](adapters/cyberpunk-red/ADAPTER.md) |
| draw-steel | Draw Steel / 2025 | SCELTA_ALTERNATIVA | assist | [ADAPTER.md](adapters/draw-steel/ADAPTER.md) |
| swade | Savage Worlds / Adventure Edition | SCELTA_ALTERNATIVA | assist | [ADAPTER.md](adapters/swade/ADAPTER.md) |
| pasion-de-las-pasiones-quickstart | Pasión de las Pasiones / Quickstart | SCELTA_ALTERNATIVA | assist | [ADAPTER.md](adapters/pasion-de-las-pasiones-quickstart/ADAPTER.md) |
| tattica-eroica | Heroic Tactics / Original | ORIGINALE | play | [ADAPTER.md](adapters/tattica-eroica/ADAPTER.md) |
| avventura-pulp-esplosiva | Pulp Adventure with Exploding Dice / Original | ORIGINALE | play | [ADAPTER.md](adapters/avventura-pulp-esplosiva/ADAPTER.md) |
| passione-e-tradimenti | Passion and Betrayal / Original | ORIGINALE | play | [ADAPTER.md](adapters/passione-e-tradimenti/ADAPTER.md) |
| everyone-is-john-2002 | Everyone Is John / 2002 original | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/everyone-is-john-2002/ADAPTER.md) |
| ars-magica-5e-standard | Ars Magica / 5e Standard | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/ars-magica-5e-standard/ADAPTER.md) |
| breathless-2e | Breathless / 2e core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/breathless-2e/ADAPTER.md) |
| wildsea-basic-2023 | The Wildsea / Free Basic Rules 2023 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/wildsea-basic-2023/ADAPTER.md) |
| city-of-mist-original | City of Mist / original core 2017–2018 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/city-of-mist-original/ADAPTER.md) |
| pokerole-2e | Pokérole / Corebook 2.0 WIP | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/pokerole-2e/ADAPTER.md) |
| mythic-gme-2e | Mythic Game Master Emulator / second edition | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/mythic-gme-2e/ADAPTER.md) |
| ryuutama-en | Ryuutama / Natural Fantasy Roleplay EN | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/ryuutama-en/ADAPTER.md) |
| cryptid-creeks-2024 | Cryptid Creeks / 2024 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/cryptid-creeks-2024/ADAPTER.md) |
| critical-sanctuary-en | Critical Sanctuary / Season 1 EN | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/critical-sanctuary-en/ADAPTER.md) |
| fate-of-cthulhu | Fate of Cthulhu / original core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/fate-of-cthulhu/ADAPTER.md) |
| pathfinder-2e-remaster | Pathfinder / 2e Remaster | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/pathfinder-2e-remaster/ADAPTER.md) |
| cthulhu-confidential | Cthulhu Confidential / original GUMSHOE One-2-One | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/cthulhu-confidential/ADAPTER.md) |
| broken-compass-2020 | Broken Compass / legacy Quickstart 2020 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/broken-compass-2020/ADAPTER.md) |
| bluebeards-bride | Bluebeard’s Bride / original base edition | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/bluebeards-bride/ADAPTER.md) |
| spire-core | Spire / The City Must Fall core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/spire-core/ADAPTER.md) |
| one-ring-2e | The One Ring / second edition | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/one-ring-2e/ADAPTER.md) |
| dolmenwood | Dolmenwood / core, edition to be confirmed by table | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/dolmenwood/ADAPTER.md) |
| end-of-the-world-ffg | The End of the World / FFG/Edge line | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/end-of-the-world-ffg/ADAPTER.md) |
| vaesen-2020 | Vaesen / core 2020 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/vaesen-2020/ADAPTER.md) |
| wilderfeast-qs14 | Wilderfeast / Quickstart 1.4 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/wilderfeast-qs14/ADAPTER.md) |
| heart-core | Heart: The City Beneath / original core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/heart-core/ADAPTER.md) |
| nobi-nobi-thriller-en | Nobi Nobi: Thriller / English rules | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/nobi-nobi-thriller-en/ADAPTER.md) |
| cowboy-bebop-quickstart | Cowboy Bebop / original Quickstart | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/cowboy-bebop-quickstart/ADAPTER.md) |
| brindlewood-bay-short | Brindlewood Bay / short English rules | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/brindlewood-bay-short/ADAPTER.md) |
| lovecraftesque-1e | Lovecraftesque / first edition | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/lovecraftesque-1e/ADAPTER.md) |
| wanderhome | Wanderhome / original core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/wanderhome/ADAPTER.md) |
| household-2e | Household / second edition Fortune System | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/household-2e/ADAPTER.md) |
| wfrp4 | Warhammer Fantasy Roleplay / fourth edition | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/wfrp4/ADAPTER.md) |
| dark-heresy2e | Dark Heresy / second edition FFG 2014 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/dark-heresy2e/ADAPTER.md) |
| wrath-glory-2020 | Wrath & Glory / Cubicle 7 revision 2020 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/wrath-glory-2020/ADAPTER.md) |
| imperium-maledictum-2023 | Imperium Maledictum / core 2023 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/imperium-maledictum-2023/ADAPTER.md) |
| shadowdark | Shadowdark / original core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/shadowdark/ADAPTER.md) |
| root-rpg | Root: The Roleplaying Game / original core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/root-rpg/ADAPTER.md) |
| non-cedere-al-sonno-2006 | Don't Rest Your Head / core EN 2006 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/non-cedere-al-sonno-2006/ADAPTER.md) |
| star-wars-ffg | Star Wars FFG / EotE/AoR/FaD lines, explicit selection | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/star-wars-ffg/ADAPTER.md) |
| ronin | Rōnin / Bare Bones / core 2024, confirm | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/ronin/ADAPTER.md) |
| vampiri-v5 | Vampire: The Masquerade / fifth edition V5 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/vampiri-v5/ADAPTER.md) |
| hunter-h5 | Hunter: The Reckoning / fifth edition 2022 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/hunter-h5/ADAPTER.md) |
| werewolf-w5 | Werewolf: The Apocalypse / fifth edition W5 | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/werewolf-w5/ADAPTER.md) |
| green-oaks-2022 | Green Oaks / base Briscola / Super Tombola by explicit choice | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/green-oaks-2022/ADAPTER.md) |
| fabula-ultima | Fabula Ultima / core IT 1.4 / EN 1.1, explicit choice | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/fabula-ultima/ADAPTER.md) |
| dragonbane | Dragonbane / original core | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/dragonbane/ADAPTER.md) |
| troika | Troika! / core, version to confirm | INDIPENDENTE_ASSISTITO | assist | [ADAPTER.md](adapters/troika/ADAPTER.md) |

The conventional reference is a descriptive estimate, not a functional ceiling. For unknown/unregistered games use CORE Unknown System Discovery after gate, without inventing a dedicated adapter or percentage. For any registered game perform each permitted, verified operation without avoidable confirmation; the declared mode and specific editorial restrictions still apply. Independent English validation remains separate.

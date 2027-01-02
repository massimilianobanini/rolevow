# RoleVow — Known limitations and readiness (V0.6 candidate)

> **V0.6 TECHNICAL PLAYTEST CANDIDATE — NOT INDEPENDENTLY PLAYTEST VALIDATED.**
> Scoped adaptation of Divertoscopio `KNOWN-LIMITATIONS.md`, public commit `08814049a1d655d7ac31028b28239a67b08fe7cf`. Italian test evidence cannot be reused as proof that RoleVow works in English.

## Current status: PUBLIC TECHNICAL TEST, NOT VALIDATED

The complete English test candidate is published for controlled technical playtests, not independently validated public use. No English end-to-end human Player or Game Master session has been certified.

## At a glance

| Area | Current public technical scope | Evidence/status |
|---|---|---|
| Platform | ChatGPT text conversations | **Planned; English runtime not deployed or tested end-to-end** |
| Player route | 77 scoped profiles with play, conditional or table-assistance mode; prominent D&D 2014/SRD 5.1, D&D 2024/SRD 5.2.1 and Daggerheart™ (unofficial experimental adapter, SRD 2.0); one-host group only where appropriate | **Draft implementation only; NOT VALIDATED** |
| Game Master route | Bounded quick improvisation, prep help, published-adventure assistance where sources are available | **Draft; NOT VALIDATED in live English sessions** |
| D&D 2024/SRD 5.2.1 | Private edition-specific adapter prepared | **NOT ENGLISH GAMEPLAY VALIDATED** |
| Daggerheart/SRD 2.0 | Unofficial experimental adapter | **NOT ENGLISH GAMEPLAY VALIDATED** |
| Hosted multiplayer | Single human host relays all players through one ChatGPT chat | **PRIVATE CONTRACT / NOT HUMAN-TESTED**; no synchronized multi-account play promised |
| Screens, images and media | Text-first; other media only on explicit request when platform supports them | **No automatic media or map promise** |
| Runtime V0.4 | Ten design candidates + four research-only ideas | **Draft adaptations; NOT FUNCTIONALLY VALIDATED** |
| Negative Price Ultra-Guarantee | **ACTIVE since 19 November 2026** under RoleVow's [published terms](guarantee/TERMS.md) | Conditional €1 net indemnity for eligible dissatisfied adults; official English form, manual review and funding limits apply |
| Feedback | [official English form](https://docs.google.com/forms/d/e/1FAIpQLSdBBYqPZkuFF0t1OeLhqHa8k2UKefT0HbHWXGabX4KDjyJuGw/viewform) is published | Optional; see [privacy notice](guarantee/PRIVACY.md), never use the Italian claim form or request payout data in chat |

## 1. What this does and does not do

RoleVow is an AI-assisted tool for *existing* tabletop RPGs. It is **not a new standalone ruleset**, not a replacement for player choice, not a certified authoritative rules engine, and not an official D&D/Wizards product. A request to roll a die must follow the user's chosen dice source; a language model's improvised number is not proof of a fair random number generator.

The design objective is more enjoyable play with less unnecessary friction; *fun, correct rules and return intention are outcomes to test*, not guaranteed facts.

## 2. Gameplay and rules limitations

- **Edition and rules:** separate adapters for D&D 2014/SRD 5.1, D&D 2024/SRD 5.2.1, and Daggerheart™/SRD 2.0 (unofficial experimental adapter). None is validated in independent English actual play.
- **Solo balance:** A single level-1 character may be fragile. High risk may include permanent failure or death; there is no hidden plot armour. Challenge balance, encounter difficulty, tactically precise maps and high-level combinations remain unvalidated in English.
- **Magic and resources:** Multiclassing, concentration, spell slots, components, inventories, rare class features, conditions and level-up choices can be mishandled by an AI; use the selected system's actual adapter/source, confirm player-owned decisions and correct errors transparently.
- **Dice:** Always ask at the first Player-character die roll unless explicit mode already exists; no silent AI roll. If no reliable permitted randomness source is available, say so and offer an agreed fallback.
- **Narrative state:** The model can forget canon, alter an NPC's knowledge, invent items or turn a player's suspicion into world fact. Snapshots/checkpoints reduce risk but cannot guarantee perfect cross-chat continuity.
- **Adventure endings:** A pause is not a chapter completion; chapter completion is not automatic level-up. V0.4 state recombination, salience, callback-scoping and sidecast rules are research candidates, not proven product performance.

## 3. Game Master assistance

The seven-intention Game Master menu includes an urgent **FAST LIVE** output contract: Flash ≤30 content words by default; Quick ≤80, Composed ≤250, In-depth as needed. No minimum; exceptions for explicit quantity, precision or safety. These are guidance for the *shape of the answer*, not guaranteed response latency or usability. Rule disputes, real-person safety concerns and legal-source questions may require slower, verified handling. The English Master toolbox and pattern index are **included in this test candidate as condensed drafts**; independent source-parity and usability reviews remain OPEN before they can be described as validated. The original Italian Master PDF is retained; the optional English Markdown GM Survival Kit is an adaptation, not a layout-identical PDF. The Design Lab (option 6) is a public technical prototype path, not independently validated.

If asked to improve a published adventure, distinguish the official reference (when actually read), existing campaign canon, secondary player reports, a model's inference and original suggestions. Do not promise exact room-by-room reproduction without the pertinent lawful source.

## 4. ChatGPT as a separate platform

RoleVow is designed for ChatGPT only in this first candidate; no claim is made about other LLM platforms. ChatGPT account status, tools, response times, context, availability, UI and subscription/usage restrictions may affect the experience. **No promise of infinite free play, no interruption, zero delays or permanent memory.** Accounts may have different features; do not require a particular plan, model setting, browser extension or account customization. The platform's privacy, content and usage policies still apply. Do not share accounts or passwords.

Do not claim that a shared ChatGPT link, a shared project or separate chats form a truly synchronized multiplayer session. If a future transport exists, it needs verification and independent tests before being offered.

## 5. Optional visuals, audio and tools

Text-only is the default to reduce latency and keep player agency clear. Images, maps, interactive widgets and audio **do not** appear automatically because a tool exists. If explicitly requested and the platform can provide them, keep fiction and game state as authoritative text and avoid visual spoilers. No tested end-to-end AI↔VTT synchronized position/HP/conditions loop exists. Music selection or uninterrupted soundtracks are not validated services.

## 6. Safety, social issues and private information

Stop, skip, change and rewind can be requested throughout play. Player decisions, voluntary PC emotions and the safety of real people take precedence over dramatic pacing. A Game Master request about harassment or interpersonal conflict is treated as a real-world concern, not in-character plot fuel. Do not request personally identifiable transcripts of other players or minors. Sensitive information should not be placed in public GitHub issues; consult [PRIVACY.md](PRIVACY.md).

## 7. Support confidence: provisional upstream estimates

**There is no independently calibrated RoleVow English support percentage.** The player-facing provisional reference estimates come from Divertoscopio and are explicitly identified as inherited, not as English measurements. Independent English validation remains **NOT EVALUATED**. See [SYSTEM-SUPPORT.md](SYSTEM-SUPPORT.md) for the canonical values, their provenance and display format. "Compatible", "implemented draft", "tested" and "validated" are different states.

## 8. International Negative Price Ultra-Guarantee: active, conditional

The RoleVow English programme is **ACTIVE since 19 November 2026 (Europe/Rome)**, as announced in the [README](README.md). Eligible adults who genuinely used RoleVow and are dissatisfied may request a symbolic €1 NET indemnity through the [official English form](https://docs.google.com/forms/d/e/1FAIpQLSdBBYqPZkuFF0t1OeLhqHa8k2UKefT0HbHWXGabX4KDjyJuGw/viewform), under its [published terms](guarantee/TERMS.md), [privacy notice](guarantee/PRIVACY.md) and current [status](guarantee/STATUS.md). One payment per person across RoleVow and Divertoscopio; €20/month gross and €100 lifetime gross all-in caps (fees and currency conversion included). Claims undergo manual review, funding checks and verification of lawful workable payment routes; neither eligibility nor payment is automatic. The Italian programme, its form and its eligibility rules are separate. Do not represent the experimental positioning phrase "the first" as an established priority claim. The active programme does not establish English gameplay validation, guaranteed enjoyment or worldwide market priority. Current terms, intake availability and payment methods must be checked before making specific commitments.

## 9. Required regression evidence before release

1. URL-only start → exact English Master / Player / Information choices, with no pre-gate overloading.
2. Explicit Play Now → exact six fields, fixed order, one-time screen, defaults and free-text acceptance; no premature system-support notice.
3. After response → first meaningful playable choice, correct 2014 level-1 sheet and user-owned actions; no duplicate onboarding.
4. First Player die → explicit consent, exact source, raw result/modifiers, no fabricated random/tool usage.
5. 2014 combat and rules → action economy, grappling/shoving, natural 1/20, spells/materials/conditions, edition firewall.
6. Progression and closing → XP/milestone contract, no double award, source-owned level changes, player-owned level-up, checkpoint without GM spoilers.
7. Master emergency and published-adventure query → usable help, appropriate source fidelity and no leaked licensed material.
8. Out-of-character questions → fiction paused; no lost time or resources; original decision point preserved.
9. Multi-turn state and V0.4 candidate features → causal integrity, knowledge separation, no false retcon.
10. Privacy/legal/guarantee copy → accurate active conditional English guarantee and official form; no automatic payout promises, Italian form, private links or unverified superiority claims.

**All release-critical English actual-play tests and independent semantic QA are still OPEN.** Static coverage of files or headings is not a PASS for any gameplay test.

## 10. Risk-ranked deployment gate

**NO-GO** if any mandatory runtime/adapter file is inaccessible, a core safety/ownership invariant is contradicted, an SRD attribution is missing, a real-world privacy flow is undocumented, or a public claim overstates the evidence. Version and release gates A–H govern a validated product launch. The owner authorized the V0.6 public technical playtest on 7 December 2026; this is not a validated product launch.

## V0.5.1 consolidation scope

All 77 quickstarts are available as experimental entry paths, not as evidence of full system emulation. [Catalog](CATALOGO-GDR.md), [support matrix](SYSTEM-SUPPORT.md) and [quickstart contract](SYSTEM-QUICKSTARTS.md) govern actual modes. The optional PEE and integrity modules load only after gate and real need. Brancalonia has 66 English indexed companions; the original cultural sources, unindexed specialist material and the Master PDF retain Italian content. No complete localization, rules fidelity or legal approval is asserted. The candidate 1.1 financial policy is not active. The actual published [terms](guarantee/TERMS.md) remain unchanged.

## V0.6 candidate spatial scope
The map rendering engine and viewer are intentionally excluded. Optional numerical geometry, known-view data and text descriptions remain. No automatic 3D, SVG, HTML or VTT map. Landing and ordinary functional interfaces are not gameplay maps.

## Proactive rules teaching — validation open
TUTOR-QUICKSTART-P0 and local adapter hooks are experimental instructions, not an executable rules engine or proof of RAW fidelity. The upstream 7th Sea playtest exposed omissions of approaches, sequence types, resources and abilities; documentation fixes do not prove consistent model behavior. Run independent English sessions using the regression cases, measure latency and correction burden. No expansion of support, rights or percentages.

The updated optional V0.2 integrity journal, Campaign Vault, Rules Lookup and advanced Math Lab are synthetic-tested utilities, not a rules engine, reliable cross-chat memory, third-party legal clearance or English actual-play certification. Independent narrative/pursuit and onboarding scenarios remain NOT_RUN until executed in separate English chats. RoleVow retains optional numerical geometry for legacy compatibility only; no graphical rendering or viewer.

## V0.6 functional-parity update — additional limits
Selective structured data covers a few Blades 2017/SRD procedures, advisory preflight, local Journal checkpoints with caller-supplied context, statement projections and revised instructions. These are not automatic chat integration, authentication, truth verification, a graph database or a universal RAW engine. Local archives preserve validated versions/patches but do not remove live Journal bounds (4,096 events, 8 MB, 512 entries per category); no live rotation. Local verification does not prove availability in another chat or cloud persistence. Context outside migrated Journal is not semantically verified. Hearing a statement does not prove its contents. Conventional inherited support references do not measure rules accuracy, enjoyment or autonomous play. English independent actual play, TtFP, latency, error reduction and satisfaction remain NOT_RUN / NOT MEASURED. No change to guarantees, licenses, transport or support boundaries.

Compatible Italian Journal snapshots can be restored in English with unchanged roll fingerprints. The pinned Italian engine can read an English checkpoint, but may reject retry of an English-origin roll because it reconstructs the localized event reason. Never reroll; use the existing committed receipt and reconcile, or stop. Bidirectional retry is not claimed.

CP33 parity candidate: 44 new experimental independent-assistance paths; no full RAW or autonomous-play promise. No independent English playtest or external licence revalidation inferred from static tests.

The multi-sensory, comedy and setting guidance is an instruction contract, not demonstrated independent conversational behavior. Independent chat and actual-play tests remain necessary; no improvement in fun, canon fidelity or LLM latency is established by static checks.
Adapted from Divertoscopio by Massimiliano Banini and relevant contributors, [source](https://github.com/massimilianobanini/divertoscopio/blob/5e6f20e6f9c0dd43920753c89060973e3df1f5e6/KNOWN-LIMITATIONS.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: English localization and RoleVow integration.

Unknown System Discovery, optional character validation, private recovery and hybrid design are experimental contracts/utilities, not a guarantee of official character creation for every game. They require actual permitted sources, execution where needed, and verification of semantic prerequisites. No automatic external lookup, save or authorized action by deterministic utilities. Independent conversational parity and LLM latency remain unvalidated.

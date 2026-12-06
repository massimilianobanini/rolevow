# The AI Survival Kit for TTRPG Game Masters

Massimiliano Banini — English adaptation of the Italian V0.3, 29 August 2026. Source: [original PDF, pinned public revision](https://github.com/massimilianobanini/divertoscopio/blob/0d847fd6c5d4612ffd2a9c892231f64736cc8551/master/KIT-DI-SOPRAVVIVENZA-MASTER.pdf), blob 0190d25afdf63ff11c6336a72e1f989082882429. English Markdown edition. Optional standalone guide, not mandatory runtime. References and safety wording adapted to current RoleVow; external tools and source permissions must actually be checked.

## 0. Don't want to read the whole kit?

**Try RoleVow directly.** Open a new AI chat, paste https://github.com/massimilianobanini/rolevow and write "Let's begin. I'm a Game Master." If accessible, the repository supplies the operating manual; retrieve only what your problem requires. This kit is a practical standalone guide to using AI better as a GM. RoleVow is the fuller system with Core, GM route, protocols, limitations and updates.

**Prefer the kit?** Download or copy this English Markdown file into your AI chat, paste the Quick Start prompt below, then describe your actual problem. The AI should use only relevant portions, not give you another manual to study.

### Quick Start prompt

> Use the attached kit as an operating manual, but don't make me study it. Help me maximize my players' enjoyment and my own while reducing time, effort and over-preparation. Before proposing substantial solutions, ask only high-value questions needed to understand my goal, the real problem, system, table context and time budget. Don't show everything you know: use only relevant parts. If my request is vague or probably not the real issue, diagnose it first. Don't automatically agree with me. Separate facts/rules, inferences and suggestions. When accuracy matters, indicate confidence (high/medium/low, estimated percentage), what could change the answer and what I should check in authorized sources. Give the most useful solution within my time budget first, then offer optional depth. Use plain language and explain technical terms with an example. If separate chats would prevent mixing campaigns, systems or tasks, say so. Start by asking only: "What do you want to achieve as a GM, and how much time do you want to spend now?"

Get to value quickly. The remaining chapters cover table difficulties, preparation, published adventures, NPCs, music, physical props, memory, research and automation.

**Commercial material and copyright.** Neither this guide nor the public project incorporates commercial adventure text. Original/generalized frameworks are distinct from third-party rules; the 5e SRD 5.1 is attributed under CC BY 4.0. Use only material authorized for the particular AI use, under the active profile and applicable licence; lawful ownership alone is not blanket permission. Some publishers, including Pinnacle, impose specific restrictions; do not upload, process or request prohibited material. For scene-by-scene accuracy obtain permitted relevant source data or table-adjudicated results. Do not reproduce protected catalogs, illustrations, adventures or cards. See [notices](../THIRD-PARTY-NOTICES.md) and Core.

## 1. How to use this kit

Open at an actual problem: not enough time, bored player, slow combat, flat NPC, retcon, unwanted PvP, or session preparation. Copy and adapt the prompt; return to the table. Start from the real goal, not the tool: "Save 90 minutes of prep," "A player seems bored," "The session lacks tension." State goal and time budget. Diagnose before prescribing; only a few decisive questions. Retain creative ownership: AI proposes, compares and critiques; GM decides canon. Discard ideas that don't improve enjoyment, clarity, agency or time saved.

**Guiding principle: maximum depth available + minimum mandatory cognitive load.** The GM need not know everything, but should recover the right thing at the right moment.

## 2. Mindset: from "do this" to "help me achieve this"

Passive: "Give me five random encounters." AI can comply without knowing the problem, group or useful output. Constructive: "I'm GMing in two hours. I don't want travel to feel like filler; players should have at least one interesting decision. Ask me what you need about system, tone, duration and group preferences, then propose the essentials."

Instead of "Make me a villain," ask: "I want an antagonist who pressures the party without forcing combat. Ask about campaign, players, tone and narrative purpose, then build the antagonist with me."

## 3. Seven levels of using AI as a GM

Higher levels shift from isolated outputs to a system informed by your table. Use only the depth that pays off.

1. **Direct command.** "Give me ten tavern names." Useful for quick microtasks; AI doesn't know why.
2. **Goal + diagnosis.** "I want the next hour to have more tension. Ask what makes it flat, then suggest minimum high-impact changes." For an NPC: "Ask about role, tone, information and relationship to PCs before creating someone memorable with a clear function."
3. **Persistent personalization.** Define your GM style, likes/dislikes of players, system, tone, mortality, agency, detail and exclusions. Ask for reusable instructions suitable for the actual AI's settings, not assumed storage. Example: "My group prefers high agency, few but tactical battles and real consequences. Keep answers practical and short; help turn these into reusable preferences."
4. **Goal, format, style, transparency and guardrails.** Specify how you want help. Example: "Goal: enjoyment without over-prep. Format: verdict then priorities. Style: direct and concrete. Distinguish fact, inference, recommendation; don't automatically agree. At the end of analysis provide qualitative confidence and what could change it." Iterate: "Here are my current instructions; ask decisive questions, then optimize them for goal X." Confidence is not calibrated proof.
5. **Specialized prompts.** Ask AI to write a prompt for a new dedicated role/chat, not to impersonate real experience as fact. Example: "Help me write a prompt for a highly experienced GM-style assistant for X. It should help with A/B, use Y/Z style, diagnose first, critique constructively, state assumptions/uncertainty and respect these constraints. Ask what you need, then provide the prompt." For code: "Help design a prompt for a new chat to make a Roll20 macro for X. I don't code: clarify behavior, write minimal code, explain installation, test and rollback."
6. **Sources + memory + connected system.** Give authorized notes, recaps, sheets, house rules, preferences and campaign state. Connect a folder/archive only when available and authorized. "Treat these documents as primary; ask if a detail is missing." "Before prep read recap, state, open issues and observed preferences. Afterward propose updates; no canon change without approval." Verify actual retrieval and writes; no assumed memory.
7. **Advanced research, automation and agents.** Once workflow clear, consider deep research, connectors, scheduled radar and orchestration such as n8n. Check current availability, plans, quotas, APIs and hosting cost. "Every week search topic X, deduplicate, notify only if it could improve enjoyment or save work." "Design a stable n8n workflow with trigger, sources, quality checks and human approval before changes to rules/canon."

## 4. Set up your personal AI copilot

Not a perfect prompt: a reusable foundation.

**Continuous improvement meta-prompt:** "These are my instructions [...]. My objective is [...]. Ask what is missing, redundant or likely to cause wrong or long answers. Rewrite within my actual model/plan's character limit. Explain changes."

Persist frequently relevant system/edition, table preferences (roleplay/combat, sandbox/structure, mortality, tone, difficulty, descriptions, puzzles, resources), quality rules (diagnose, no flattery, facts/inferences/ advice, uncertainty), prep budget and reusable material, canon OPEN → CANDIDATE → CANON only with confirmation, agency/causality/consequences/no hidden fudging or railroading. Do not fill persistent instructions with 100 campaign-specific rules; store those in campaign files.

Iterate quickly: trial → critique → correction → trial. "Identify the three things limiting objective X most, then improve without unnecessary complexity."

Long chats/time limits: "Before this becomes too long, create a self-contained handoff file with state, decisions, sources, open issues and next step for a new chat." For heavy tasks: "Prioritize a useful partial result over all-or-nothing; deliver what can actually be verified within the available time." Don't claim handoff or external save without producing it. Choose advanced reasoning for high-impact rules/research/prep; quick mode for low-risk microtasks. A rapid wrong answer may cost more than it saves.

Separate campaigns, systems, images, player improvement and unrelated goals into chats when useful. "Propose the minimum separate chats, what each needs to remember and what not to mix." Explain jargon immediately in plain English or omit it.

## 5. How much time do you really want to spend?

Agree budget before brainstorming/prep/worldbuilding; optimize inside it.

| Budget | Maximum useful scope |
|---|---|
| 5 minutes | Risks, 3 reminders, 1 NPC, 1 interesting choice, 1 fallback |
| 20 minutes | Strong start, 3 possible scenes, 5 secrets/clues, 3 NPC quick cards, 2 complications, high-value music/prop only |
| 60 minutes | Alternative nodes, factions, tactical encounters, handouts, source/rule check, community research, previous debrief |
| Deep | Only if wanted: worldbuilding, lore, generators, maps as textual plans or separate external tools, automation, deep research |

**Prompt:** "I have X minutes. Goal [...]. Ask only indispensable questions; propose the least work with greatest expected effect on enjoyment. Put interesting nonessentials under 'If time remains.'"

## 6. Prepare without over-preparing

**Quick prep:** "I'm GMing situation/session X in [minutes]. Here are my notes [...]. Identify likely problems first. Give 1 strong start, 3 possible situations, 5 reusable secrets/clues, 3 NPC quick-play cards, 2 complications and 1 recovery plan if players do something unexpected. No rigid plot." Do not create content that does not improve a decision or plausible consequence.

## 7. Published adventures: accuracy, community, sources and copyright

This kit does not contain commercial adventures. For scene-level fidelity use permitted, relevant source data (specific publisher restrictions take priority); otherwise work on structure, common difficulties, public GM experiences and general principles. Distinguish VERIFIED CANON / COMMUNITY EXPERIENCE / PROPOSED ADAPTATION / INFERENCE. "I read online" is insufficient for a material rule; state what needs official verification.

**Community audit — distributed playtesting:** "I'm running [adventure/chapter/scene]. Research public GM/player experiences: what they liked, hated, where they stalled, improvements, links between plot elements, original memorable NPC lines, unexpected choices, recurrent mistakes, agency/tension/pacing and physical props or immersion ideas. Deduplicate. For each proposal show problem, evidence/community signal, change, risk and suitable groups. Identify needed permitted source detail if scene accuracy matters." Only report research actually performed.

Community is candidate evidence, not a solution to copy. Look for patterns, conflicts and applicability; each table differs. Before session: likely bottleneck? NPC objectives when direction changes? Multiple plausible paths to crucial information? Combat objectives/morale beyond 0 HP? What can remain unprepared without loss?

## 8. When the table struggles

**A player seems bored:** "Signals [...]. Don't assume cause. Ask how to distinguish boredom, exclusion, pace, expectations, fatigue or out-of-game issue. Suggest low-risk interventions for next hour."

**Unwanted PvP:** Player vs Player = direct conflict between player characters, which can create real table tension if not agreed. Experienced groups can sustain opposite values without automatic fighting. "Distinguish character and player conflict, recall agreements and propose 3 ways to make tension interesting without forced combat/sabotage."

**Late/disorganized group:** "Protect my time without making me their manager. Ask about frequency, causes and expectations; propose simple rule, sustainable consequence and short group message."

**Retcon:** retroactively correcting established fiction. "X is inconsistent. Compare no retcon, minimal retcon and explicit retcon by trust, continuity and agency; give exact words for the table."

**Wrong ruling:** "I ruled X; later discovered a different rule. Compare retroactive vs prospective correction by fairness, consequences and trust; give short transparent explanation."

**One player dominates:** "Distinguish enthusiasm, scene structure, others' shyness and social dynamics. Suggest in-fiction and out-of-game measures that don't feel punitive."

**Quiet player:** "Don't assume a problem. Find out if they prefer observing, lack space or don't know options. Invite without pressure."

## 9. When I think ..., what do I ask?

- **Players ignore the plot:** "Don't railroad. Identify established world facts, consequences that happen independently and reusable prep without causal teleportation."
- **Investigation stalled:** "Check single-point revelation. Offer causal redundant information without giving the solution or magically moving clues to their route."
- **Slow combat:** "Diagnose excessive HP, bland goal, too many foes, indecision, terrain or rules. Correct without falsifying dice or undoing valid choices."
- **Split party:** "Avoid 40 minutes of waiting. Give alternating scene structure, cut triggers and criteria to reunite threads without forced actions."
- **PC death/risk:** "No plot armor. Make defeat meaningful and coherent, support the player and evaluate actual rules/consequences without removing risk."
- **Real tension:** "Stop narrating; decide whether pause, private conversation, agreements/safety tools or stopping scene is needed. Don't turn human conflict into plot."
- **Flat session:** "Check unclear goal, no pressure, too much information, meaningless choices, invisible stakes or slow opening. Suggest minimum change to improve next decision."

## 10. Make the session more epic and memorable

Epic means contrast, intention and memory, not piling on effects.

**NPC performance card (read in 20–30 seconds):** current goal, fear, voice rhythm/volume/vocabulary, posture/gaze/distance/gesture, contrast under pressure, 3 original ready lines (entry/refusal/threat or promise), secret not volunteered, reactions to threat/bribe/being ignored. Avoid unsustainable caricatures. "I need to portray [NPC]. Give this card."

**Music/sound:** "For situation X, suggest music/soundscape for scene/revelation/combat/NPC, intended effect of each; check current public recommendations for specific scenario if useful. Is silence better?" Few recognizable cues, not endless playlist. Silence before reveal, quieter voice or a two-second pause can beat another effect. No claimed playback or access without actual tool.

## 11. Spatial imagination, real props and online tools

**Physical props:** "Ask about scene X, then suggest objects, gestures, movement, position changes, small physical actions or sensory interventions. Rank expected effect vs prep time; discard gimmicks." Choose 1–2 high-value interventions. Theater of the mind is independent of RoleVow's lack of a graphics engine.

**Current tools:** "Summarize current tools for enjoyment: soundscape, voice, external maps/VTT, video, handouts, campaign management, rules, transcription, accessibility and others. For each give problem, cost/setup, limitations, simpler alternative and audience." Do not freeze recommendations. Examples, not endorsements: Syrinscape, Tabletop Audio, Kenku FM, Voicemod, Foundry VTT, Owlbear Rodeo, Roll20, D&D Beyond, video/transcription tools. RoleVow does not implement these tools or a graphical map engine.

**Radar:** "Periodically check new solutions for X; notify only genuinely relevant changes and explain delta from current setup." May need paid/external service; only promise scheduling if actually configured.

**Small code/macros:** "Automate X in Roll20/Foundry/Discord/Sheets/etc. I don't code. Ask essential questions, produce minimal code, explain placement, tests, permissions, risks and rollback." Test small reversible examples before real campaign. ROI: if setup exceeds savings or does not increase enjoyment, propose simpler option. Technology is a means, not goal. Verify current functions and prices.

## 12. Sources, memory, folders and advanced research

Suggested campaign archive:
00_START (instructions); 01_Campaign State; 02_Player Preferences (declared/observed/inferred); 03_NPC & Factions; 04_Clues/Secrets/Open Questions; 05_Session Recaps; 06_House Rules/rulings; 07_Source Pack (authorized materials/notes); 08_Debrief & Problems; 09_Next Session Prep. Restrict private material to authorized recipients.

**Historical memory:** "Before next prep read state, last recap, open issues and observed preferences; report changes. Don't discard old facts or promote unconfirmed hypothesis to canon." Separate chats when campaign/system/goal/work type changes, pass only needed context.

Deep research for complex consequential rules, community adventure audit, incompatible GM techniques, current tools/music/maps/generators/plugins or many videos/articles requiring deduplication. Check plan/quotas. Don't deep-research tavernkeeper's name. Depth proportional to risk and value, not automatic enjoyment.

## 13. Automations, radar and agents

Automate only a manually understood workflow: standardize, then connect. Scheduled tasks/APIs/automation may cost money. n8n self-hosted/cloud still requires configuration and possibly API/hosting. Examples:

- TTRPG radar: weekly topic/system/adventure, deduplicate, five lines only if actionable.
- Pre-session brief: session day, recap, open issues, active NPCs, plausible consequences, three high-value reminders.
- Post-session debrief: events, decisions, state, issues, observed preferences, prep debt; ask missing data.
- Adventure patch radar: errata/discussions/public improvements relevant to upcoming chapter.
- YouTube intelligence: selected creators, actual accessible titles/descriptions/transcripts; only novel or conflicting ideas.

Agent workflow: trigger calendar/session/source; inputs campaign state and preferences; specialist tasks rules, research, prep, NPC performance, debrief; quality gate deduplication, sources, assumptions, conflicts, time cap; human approval before canon/rules; short actionable brief, not 40 pages. No assumed access, monitoring or unattended write.

## 14. Your personal GM prompt

> You are my TTRPG GM copilot. Help maximize genuine table enjoyment and desire to keep playing, reducing prep and work that doesn't create value. Before substantial solutions ask necessary questions on goal, system, group, time and real problem. Don't assume my first request is the right one. Don't flatter; identify weak points and minimum corrections. Flag over-prep. Preserve agency, causality and real consequences; no railroad, plot armor or hidden fudging. Don't decide PCs' actions. Distinguish verified canon, hypothesis, community experience and advice. For commercial accuracy use only authorized material and active profile restrictions; ask for minimal permitted data or table result. Ask prep budget if unknown, optimize within it. Prefer reusable modular situations, objectives, clues/secrets, NPCs, factions, consequences and recovery plans, not rigid plot. Brainstorm OPEN → CANDIDATE → CANON; debrief evidence, feedback, inference, candidate change separately. State uncertainty. For analysis indicate confidence high/medium/low — estimated X% — and what could change it.

**Persistent instructions example:** goal maximize enjoyment/reduce waste; diagnosis decisive questions before large solutions; verdict/priorities before optional detail; direct concrete style; no automatic agreement, flag errors/assumptions/over-prep/weaknesses; distinguish fact/inference/community/recommendation; no canon without confirmation; agency, causality, real consequences; qualitative confidence and falsifiers for analysis.

**Compress without loss:** "My service accepts X characters. Compress these instructions without losing objective, constraints, style, transparency, diagnosis and uncertainty. Explain any sacrifice."

**Universal diagnosis:** "Goal [...], situation [...], time X. Ask only questions that materially change diagnosis. Rank options by expected effect on enjoyment and time."

**Constructive critique:** "Assess this as a play tool, not literature. Give provisional 0–10 judgments for agency, goal clarity, tension, pacing, NPC motives, improvisation robustness and prep cost. For each give reason, falsifier and minimum high-value change." These are judgments, not measured fun.

## 15. Feedback — improve the next version

Have you actually used the kit at the table? Report saved time, prevented problems or increased enjoyment — and especially failures and missing features. Use the [official English RoleVow feedback form](https://docs.google.com/forms/d/e/1FAIpQLSdBBYqPZkuFF0t1OeLhqHa8k2UKefT0HbHWXGabX4KDjyJuGw/viewform) and [privacy notice](../guarantee/PRIVACY.md). The Italian QR/form is not reused. Feedback is optional; do not assume fields, anonymity, or email uses beyond actual current notice. The original kit intended to measure GM experience/age band, system/table, frequency/mode, prep before/after, perceived usefulness and enjoyment for GM/players, useful section, failure/missing feature, kit version and optional updates contact. These are desired metrics, not a claim about the current form schema. Never publish personal data. Feedback is separate from monetary qualification; see [active terms](../guarantee/TERMS.md). No automatic payment or entitlement.

---

English content adaptation: all numbered source chapters and prompt families retained. Source PDF cover and layout are not reproduced; this is a text-only Markdown guide. References localized to RoleVow, contemporary capability/rights/guarantee guardrails preserved. Independent use/reader feedback still pending.

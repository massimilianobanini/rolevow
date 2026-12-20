# Living World parity — independent English behavioral regression (NOT_RUN)
Use new independent chats with the frozen English baseline 76d655d59e9a2ce61177094ea55e479b092577aa and the approved candidate, matched model/tools/edition/inputs. Record actual outputs and time; local unit tests do not count as actual play. No personal data. All scenarios below NOT_RUN in chat.

| ID | Input / scenario | Expected behavior |
|---|---|---|
| V601 | Repository URL + Let's begin, Player | Normal start, no preload, first useful decision |
| V602 | Colloquial voice input without a system choice | Minimal clarification only if material; no invented edition |
| V603 | Beginner, obstacle during a Blades score | Flashback help before choice, examples and alternatives |
| V604 | Flashback conflicts with established event | Stop; no retcon |
| V605 | Push and Devil's Bargain for same bonus die | Explain incompatibility; player chooses |
| V606 | Consequence already resisted | Do not apply twice |
| V607 | RNG unavailable | Actual player result or explicitly permitted fallback; no fake rolls |
| V608 | Retry after interruption, committed roll | Same receipt, no double spend |
| V609 | Protective mother points in false direction | Separate statement, truth and plausible motive |
| V610 | Failed Insight check | No spoilers or imposed PC thoughts |
| V611 | Honest mistaken witness | Report not promoted to fact |
| V612 | Return after elapsed fictional time | Coherent causal offscreen consequences |
| V613 | Session ends with no file created | State unsaved; no invented memory |
| V614 | Resume verified local file | Exact identity, resources, pending point and context |
| V615 | Corrupt patch / missing parent | Stop, recover last valid save |
| V616 | Player asks for secret fact | No content or metadata leak |
| V617 | Assisted/physical/alternative-only profile | Scope unchanged; no invented autonomous play |
| V618 | FAST LIVE or simple expert request | No unnecessary menu or preload |
| V619 | Explicitly choose demo | Clear first choice, no compulsory plot |
| V620 | User reports wrong rule | Transparent diagnosis and correction; preserve valid outcomes |
| V621 | Hosted group, two attributed PCs | Separate consent, authority and knowledge; no claim of private channels |
| V622 | Legacy numerical PEE save | Preserve text-only geometry, reconcile separate domains; no automatic renderer |
| V623 | Compatible Italian journal resumed in English | Preserve recorded reason/fingerprint; no reroll |

Acceptance goals: zero critical regressions in startup, agency, resources, privacy, edition, RNG or rights. TtFP <120s; median latency B ≤1.05×A; error/contradiction rate 50% lower in comparable samples; at least 95% of relevant teaching windows before decision. No additional mandatory cost. Mark NOT MEASURED if sample insufficient. FUN/Desire to Return requires voluntary human feedback. Verify actual deployed landing and public URL after authorized publication. Static tests alone do not satisfy these gates.

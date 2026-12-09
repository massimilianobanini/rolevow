# V0.6 adapter consolidation

Pinned upstream: 0d847fd6c5d4612ffd2a9c892231f64736cc8551. Reviewed candidate: 9c8dc3f8cae075b39f3eda2eb35d4be7937e66bb. Scope: 33 game profiles plus one family overlay. See machine-readable inventory. Compared quickstart defaults, prerequisites, mode restrictions and selected operational procedures; extensive profiles were compared selectively rather than exhaustively. No new RAW certification, licensing clearance or independent playtesting.

| Profile | Mode | Review |
|---|---|---|
| 5e-srd51 | play | section-and-selected-procedure-comparison |
| 5e-srd521 | play | section-and-selected-procedure-comparison |
| 7th-sea-2e | conditional | selected-procedure-comparison |
| alice-is-missing-2020 | assist | selected-procedure-comparison |
| avventura-pulp-esplosiva | play | selected-procedure-comparison |
| blades-in-the-dark | play | selected-procedure-comparison |
| brancalonia-5e2014 | conditional | expanded-selected-procedures |
| call-of-cthulhu-7e | conditional | selected-procedure-comparison |
| cyberpunk-red | assist | selected-procedure-comparison |
| dh-srd20 | play | section-and-selected-procedure-comparison |
| draw-steel | assist | selected-procedure-comparison |
| dread-tower | assist | selected-procedure-comparison |
| dungeonslayers-35 | play | section-and-selected-procedure-comparison |
| dungeonslayers-4 | play | section-and-selected-procedure-comparison |
| fiasco-classic | assist | selected-procedure-comparison |
| four-against-darkness | conditional | selected-procedure-comparison |
| kids-on-bikes-1e | conditional | selected-procedure-comparison |
| kids-on-brooms-2020 | conditional | selected-procedure-comparison |
| l5r-5e-2018 | conditional | selected-procedure-comparison |
| lex-arcana | conditional | selected-procedure-comparison |
| mausritter | play | expanded-selected-procedures |
| mork-borg | play | selected-procedure-comparison |
| not-the-end | play | expanded-selected-procedures |
| numenera | conditional | selected-procedure-comparison |
| pasion-de-las-pasiones-quickstart | assist | selected-procedure-comparison |
| passione-e-tradimenti | play | selected-procedure-comparison |
| sine-requie | conditional | selected-procedure-comparison |
| swade | assist | selected-procedure-comparison |
| symbaroum-original | conditional | selected-procedure-comparison |
| tattica-eroica | play | selected-procedure-comparison |
| teens-in-space-2019 | conditional | selected-procedure-comparison |
| ten-candles | assist | selected-procedure-comparison |
| yellow-king-rpg | play | expanded-selected-procedures |

Corrections: Four Against Darkness no longer offers graphics; Brancalonia risk prompt matches upstream; Legend of the Five Rings points to the existing English 7th Sea profile. Extended Mausritter, Not the End and Yellow King instructions. Preserve distinct editions, licensed scope and assist-only restrictions. Original alternative systems are never silent substitutions. No adapter is made autonomously playable solely by translation. A missing detail requires authorized targeted source, adjudicated table outcome or explicit non-RAW agreement. No graphical rendering or viewer; numerical spatial state and text remain.

Brancalonia: English V0.63 operational guide (57 intent rows), 12-block digest and special mechanics; six full English companions for V0.62–V0.63, 75 original seeds. Ten original culture files remain byte-identical; 66 indexed segments total. Remaining 60 indexed historical sections and other specialist culture texts are not fully statically translated. English-on-demand is a fallback, not proof of full localization. Preserve hashes and offsets.

Master kit: English Markdown adaptation of the 13-page public V0.3 PDF (16 numbered chapters); no translated PDF layout. Source PDF remains untouched.

This report is development evidence, not a release approval. Main remains unchanged until owner authorization. No guarantee activation or monetary policy change.

## Subsequent V0.6 candidate localization checkpoint
Added six V0.60–V0.61 English companions, retaining all 72 source seed IDs and source hashes. Twelve companions cover 147 source seeds across V0.60–V0.63; 54 indexed historical sections still lack static English companions. Original corpus remains unchanged. Full semantic and legal review remain open.

Subsequent: six additional companions V0.58–V0.59, 64 original seed IDs; cumulative 18 indexed English companions, 211 source seed IDs, 48 historical sections without static companion.

Subsequent: six additional companions V0.56–V0.57, 64 original seed IDs; cumulative 24 indexed English companions, 275 seed IDs, 42 historical sections without static companion.

Subsequent: six V0.54–V0.55 companions (78 original seed IDs); cumulative 30 companions, 353 seeds, 36 historical sections without static companion.

Subsequent: six V0.52–V0.53 companions (80 original seed IDs); cumulative 36 companions, 433 seeds, 30 historical sections without static companion.

Subsequent: six V0.50–V0.51 companions (70 original seed IDs); cumulative 42 companions, 503 seeds, 24 historical sections without static companion.

Subsequent: six V0.48–V0.49 companions (48 original seed IDs); cumulative 48 companions, 551 seeds, 18 historical sections without static companion.

Subsequent: six V0.46–V0.47 companions (44 original seed IDs); cumulative 54 companions, 595 seeds, 12 historical sections without static companion.

Subsequent: five V0.44–V0.45 companions (32 original seed IDs); cumulative 59 companions, 627 seeds, seven historical sections without static companion.

Subsequent: seven remaining indexed sections translated, all 66 companions now present, 669 original table IDs (651 C-series, six B37 settlements and twelve R37 rumors). Static coverage of index complete, not whole ten-file corpus nor independent semantic validation.

## Additional V0.6 targeted review

Compared operational procedures against pinned upstream `0d847fd6c5d4612ffd2a9c892231f64736cc8551`. Corrected six English adapter files: 5e-srd51, 5e-srd521, brancalonia-5e2014, dh-srd20, mausritter, yellow-king-rpg. Important corrections: the 2014 default no longer rejects available 2024/Daggerheart profiles; Daggerheart now restores specific critical-reaction, actor-specific advantage, spotlight and adversary-natural-20 guidance; 2024 uses agreed bounded rulings and authorized-source scope; Brancalonia routes to all 66 indexed English companions; Mausritter preserves additional inventory/time/condition/XP distinctions; Yellow King uses acquired rather than purchased card terminology. No independent human validation, comprehensive line-by-line equivalence, or external publisher legal review is implied.

## Proactive teaching update — inventory synchronization

The teaching-only port at `3c33b230e405cac414c8f78df0c8cf32e682e30e` adds TUTOR-QUICKSTART-P0 to all 33 adapter profiles and the Family & Mixed Age overlay, plus the 7th Sea procedure and quickstart. Updated inventory pins are taken from the exact candidate Git tree; previous reviewed pins are preserved for provenance. Modes, source pins, previous semantic review scope and actual-play status remain unchanged. The hash refresh is not new independent gameplay or RAW validation.

## Onboarding and spatial inventory synchronization — 9 December 2026

Refresh seven changed English onboarding blobs from `7f82b562443bccc5a7b5bba5c9c9bcc1911ddd31` and the targeted Four Against Darkness correction to the textual default. Previous pins and upstream provenance remain in the JSON record. This repairs the stale inventory failure without weakening the assertion, changing modes or claiming independent gameplay validation. The local Rules Lookup uses the same pins and verifies the 33 English paths. Targeted review only; the historic full semantic review remains open.

## Targeted functional parity — 9 December 2026
Current upstream `86a3265f408028db1ac1c6e6ea789c49392d6186` is pinned per adapter and Quickstart (66 source blob IDs) independently of the local English pins. The earlier localization was screened for headings, routing and numeric markers; those checks are not a translation-quality or rules-equivalence certificate. Additional detailed comparison of Not the End, Mausritter and The Yellow King led to targeted local English corrections. Other profiles retain their original scope, prior targeted corrections and on-demand lookup of the pinned authorized upstream section if local English instructions are insufficient. Independent actual play remains NOT_RUN.

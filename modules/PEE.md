# Map engine — experimental PEE V0.4D (V0.1 retained for compatibility)

Original Divertoscopio module, adapted for RoleVow. Activate after the gate, on an exploration/map request or when the adapter needs spatial precision. Not a resolution system or replacement for the active RPG rules. No new question or compulsory map in quick start. If the Core graph suffices, continue without loading code or coordinates. Graphics are always optional. If rules require precision, retain the necessary distances and positions without imposing a drawing.

## Map choice at the first spatial need (Game Master → Player)

After the initial gate, when actual spatial exploration or a meaningful tactical decision is about to begin (dungeon, ship, castle, city, combat or equivalent), offer the following choice once per spatial context, adapting only the place name when appropriate, before the first meaningful spatial decision. Do not introduce a new initial menu, or repeat it if the preference is explicit or saved. Do not interrupt an action; if the choice arises during exploration, use the next natural moment.

> **Game Master → Player**
>
> Would you prefer to continue with descriptions or see a map of the areas you know?
>
> 1. **Text (faster):** descriptions and essential connections, without generating graphical maps.
> 2. **Graphics (experimental):** a map of discovered areas, with consistent rooms, doors and connections. It requires more processing and may slow the game because geometric and visual consistency are checked. The engine is not perfect yet and is being improved.
>
> You can switch during the game without losing progress.

Without an explicit choice, continue in text mode; never force waiting for a response. Graphics are opt-in, not the price of correct play. A direct map request counts as opt-in: state the limitation once, without repeating the question. Save dungeon ID, preference, whether the notice was shown, physical state and group knowledge. Change the view, not canon, positions, dice or consequences. Show the map on material visible change or request, not the warning every turn.

**Actual capability:** the original [legacy reference code](pee/pee.py) is usable only if the assistant can really read and safely execute Python, keeping a ledger and snapshot consistent with Core. Never claim execution or creation of a map that did not occur. For the advanced candidate, use the separate package `pee_v04d/pee` and its [contract](pee_v04d/CONTRATTO.md) only if the relevant capability and localization are available. Do not make legacy and advanced versions simultaneous authorities. If code cannot be executed, briefly explain and offer a text graph or schematic based on known state, explicitly not engine-verified. Do not force manual upload or tool installation. For existing maps or official adventures use only permitted data; do not regenerate an already established layout. Never show unknown or secret rooms. Generative illustrations are not metric oracles. Tactical distances use actual adapter rules; PEE grid units are not automatically metres or combat squares.

## State and procedure

1. Set environment, scale and constraints only when material. Keep stable room, door and connection IDs. Distinguish a connection, geometric contact, visible door and actual traversability. Room contents and rule category do not change with shape or rendering.
2. Generate only what prep or the current decision requires, consistent with canon and sources. For agreed random procedures, use an actual source and record raw results; never replace a determined result or choose after a roll to steer the story. The original local generator uses an explicit seed, not official RPG tables. Do not copy Four Against Darkness shapes or tables.
3. Graph: node, type, links, doors, group, position and known information. Separate secrets; show only authorized views. Each group retains its own route and knowledge; physical state is shared, knowledge is not. Player views contain no coordinates or IDs of unknown rooms.
4. Before movement, verify connection, access, blocks and relevant cost/risk. Record position only after authorized resolution. No teleportation, duplicate doors or new rooms on return. PEE does not resolve locks, encounters or time: Core/adapter owns those. Do not open deliberately inaccessible routes to force a solvable dungeon.
5. On request, draw determined coordinates and scale without changing topology. Before adding geometry check collisions, links and space. Stop before commit on conflict and reconcile without regenerating canon. Declare missing data; illustrations are not authoritative measurements. Contact is not a door. Directional passages and blocks depend on system; V0.1 only models bidirectional square-cell links.
6. Rendering reads state without events. Show only visited rooms, known doors and authorized positions. Without coordinates use a text graph. Never use a generative image as authoritative distance. Changing graphic/text view must not alter state; retain required coordinates when hiding the map.
7. Reuse P0-09 event IDs and ledger. Same ID/payload replays without new effects; conflicting ID stops for reconciliation. Save system, environment, events, mode, seed if relevant, positions, doors, GM secrets and per-group knowledge. A player view is not a GM backup. Never claim cross-chat storage, signatures or synchronization without actual capability.

## Legacy V0.1 — historical capabilities and limits (not the advanced candidate)

Usable text contract and reference Python model: lazy expansion of original rooms on a grid, doors, group/split, discovery, locks, adjacent cycles, replay and SVG for known rooms. ChatGPT does not automatically execute it; use only with real capability, otherwise manual narrative/graph. Minimal logical geometry is stored even in graph mode; this is not a measurement of conversational runtime cost. V0.1 does not implement multiple floors, arbitrary shapes, line of sight, continuous distances, system-specific tactical scale, complex content generators, procedural key dependencies or dynamic simulation. These limits apply only to V0.1. The advanced candidate is separate, not a universal prerequisite.

## Advanced candidate V0.4D

Do not change topology when switching views. After opt-in and actual need, the separate package provides SceneCombat/CombatSession, fog, heights, grids, tactical relationships and parametric effects. Read only the V0.4D contract and relevant modules, not tests or examples. Migration needs canon reconciliation and one spatial authority, not destructive automatic migration. For systems other than D&D 2014/2024, use actual parameters and rules, not D&D defaults. Tags, projections and sampling are not complete resolution. Never expose private data, errors, secrets or GM IDs. For UX consult `../UX-INTERAZIONI.md` only if available and relevant: visible revision derived from known view, scale, height, symbols, legend and text; previews optional for already unambiguous actions. Render on authorized view change or request. Offline HTML is not synchronized. No live support, UVTT or independent validation claims. If English rendering is incomplete, use immediate English text fallback. Code is not executed automatically.

## UX2 — offline viewer

Saved HTML is not live state. It supports selecting observed elements, a two-point ruler, token selection, pan, minimap of crop, endpoint heights and drafts to copy into chat. Drafts are not executed actions. The GM verifies revision, state and rules before resolving; spell parameters must come from permitted sources, never invention.

### Authority and integration

PEE is authoritative only for verified migrated spatial facts. The separate experimental session integrity journal does not provide atomic transactions across engines. For actions affecting both, prepare the adapter outcome, check revisions and authorization, retain receipt IDs and reconcile before narration. If one update fails, never blindly repeat a resource debit or movement. Stop only the inconsistent resolution and make an authorized correction. Do not claim synchronization or complete integration.

**RoleVow candidate status:** original Python source staged from Divertoscopio commit 6e99a0c1b1680f2e65de934dc3cdc237a27ada51. Internal identifiers and some interface/error text remain Italian until localized. Do not expose unlocalized graphics as an English-ready feature; use English text fallback until the renderer passes localization checks. No independent English actual-play claim.

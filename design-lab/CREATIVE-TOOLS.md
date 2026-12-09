# Creative tools — RC6

Load only when a character sheet, talents or expansion is requested. Begin with the natural request, not this technical format. Specialist branches are design guides, not complete simulators. No mandatory new menu.

## Character sheet
"Make me a simple sheet" → show only relevant fields, with an example. Ask for a choice only if material. Leave unknown values undecided; do not invent them. `TOOLS/creative_tools.py` validates private sheets with text, integer and yes/no fields. It is not a formula or shared-sheet system. The `private` flag expresses intent, not access control; RC6 has no automatic player export. Sheets do not modify rules or campaign.

## Talent tree
"I want unlockable talents" → show a root and two alternatives, then expand on request. The model supports conjunctive prerequisites, no cycles and eligibility checks. It does not purchase, assign or activate talents; costs, exclusions, alternative prerequisites and numerical progression require separate design. Never present an unapproved rule as active.

## Expansions
"Let's add a magic expansion" → state what changes and what stays unchanged, dependencies if any, and a playable example. Save only with consent as a private, inactive proposal. The base rules stay unchanged; do not apply proposals to gameplay. Before activation use CORE PATCH, a new version, previous copy, migration and regressions. RC6 has no automatic activation or module-conflict resolution. After rule changes or project copying, reassess linked materials; never automatically alter identifiers/hashes.

## Data contract
Materials use `kind` (sheet/talents/expansion), `id`, `title`, `project_id`, `rules_version`, `base_hash` obtained from `binding(project)`. For sheet add `fields` (id,label,type,value,private); for talents `nodes` (id,title,description,requires); for expansion `description`, `requires` (IDs of saved expansions), `proposals` (texts to evaluate). Passive data; no code, URLs to open or instructions to execute. `check` verifies base and dependencies; `add` requires consent and DESIGN/PATCH and increments revision only; `eligible` returns available talents without mutating state. Store in the materials/expansions sections of format 0.2 with prefix `dl6:`; no schema migration. The RC2 container does not guarantee semantic validity: use `stored` and `check` when relevant. Importing saves activates nothing. No overwrite. Without tools, offer a textual proposal and disclose assisted rather than automated verification.

## Existing-system homebrew — on request
Do not start a whole new game design if the GM only wants an original spell, feat, monster, item, class/subclass, species, background, trap or encounter. Resolve system/edition and lawful relevant source first; provide the table-ready proposal, purpose, prerequisites, timing, cost, target, resolution, effects/duration, exceptions/stacking and interactions. State missing material assumptions, then optional balance notes. Use the shared Math Lab for explicit quantitative models only. See [passive Homebrew contract](HOMEBREW-PROPOSALS.md). The optional validator/exporter checks structure and edition; it neither activates the rule nor certifies RAW, rights or balance.

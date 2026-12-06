# Project state and dashboard — RC2

A project has a stable ID, title, rules version, save revision, goal, DESIGN/PLAY/REVIEW/PATCH mode, decisions with IDs/status, dependencies, open issues, changelog and test evidence. Save revision differs from rules version. Campaign and trial state are separate. Preserve each trial's frozen rules. A setting change is not necessarily a rule change.

"Project status": brief UX.md view (title, last decision, next step, save status); expand version, goal, decisions, problems and tests only on request or if indispensable. Unknown = not verified. No arbitrary percentages or unsupported test claims. "Modify": preview delta, dependencies and suggested regressions. Do not patch during PLAY.

Current format: SCHEMAS/project-v02.schema.json; RC1 retained for explicit migration. IDs opaque and unique. Missing referenced IDs, declared dependency cycles, invalid status and inconsistent revisions block automatic import. Dependencies are prerequisites, not reciprocal narrative references. No automatic merge of divergent saves: preserve both and show conflicts. Do not remove approved rules without consent.

The hash of the last verified export is a session fact, not a value invented or embedded in the same file. Compare current canonical content with verified exported content; if unavailable say "Last save not verified." Export alone does not increment revision or prove user retained the file. Increment revision on project-state change; rules version only on approved rule change.

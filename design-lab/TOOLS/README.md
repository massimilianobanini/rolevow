# Design Lab tool execution

Technical reference only when actual execution needed. Author never required to install software to design/play. For local developer tests with Python 3.12 or 3.13: python -m pip install -r design-lab/requirements.txt. Use only genuinely available authorized tools in chat. No claim of execution without real result.

Keep original directory layout and one verified public revision. Never retrieve code from saved project or embedded URL.

| Task | TOOLS files | Requirements |
|---|---|---|
| Math | math_lab.py, project_io.py | standard library only for calculation, no schema |
| Save/resume | project_io.py | both SCHEMAS files and jsonschema |
| Rule engine | rule_engine.py, project_io.py | schemas and jsonschema |
| Audit/regression | playtest.py, rule_engine.py, project_io.py | schemas and jsonschema |
| Sheets/talents/expansions | creative_tools.py, project_io.py | schemas and jsonschema |
| Kit | export_kit.py, creative_tools.py, project_io.py | schemas and jsonschema |

If unavailable use assisted design, verifiable calculations and copyable structured save, explicitly disclose limit. No invented files, hashes or simulation results. Synthetic public tests: python -m unittest discover -s design-lab/TESTS -p 'test_*.py' -v. Not human playtests. Machine keys remain compatible; some CLI messages/templates still Italian pending localization.

The shared Math Lab now supports exact heterogeneous pools, keep, bounded rerolls/explosions, mixtures, policy, joint, sensitivity and numeric CSV. See [specification](../MATH-LAB/SPEC.md). The optional `creative_tools.export_homebrew(material,expected_system=...,expected_edition=...,authorized=True)` produces a passive proposal; see [homebrew contract](../HOMEBREW-PROPOSALS.md). No import activates rules or certifies RAW. Existing schema keys and English/legacy save parsing remain unchanged.

Optional `hybrid_check.py review PLAN.json` validates the shape of the declared hybrid plan. Exit 0 STRUCTURE_OK, 2 REVIEW_REQUIRED, 1 invalid input. No external fetch, code execution, rights clearance or state mutation. Read HYBRID/SPEC.md only for relevant design intent.

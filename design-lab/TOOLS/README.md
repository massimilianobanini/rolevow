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

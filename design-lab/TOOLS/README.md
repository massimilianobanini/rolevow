# Esecuzione degli strumenti del Design Lab

Documento tecnico, da consultare solo quando una richiesta richiede realmente esecuzione. Non chiedere all’autore di installare software per progettare o giocare.

Per una prova locale con Python 3.12 o 3.13: `python -m pip install -r design-lab/requirements.txt`. L’installazione è facoltativa per chi sviluppa o collauda; in chat usa soltanto strumenti effettivamente disponibili e autorizzati. Non affermare di averli eseguiti senza un risultato reale.

Conserva i file nella struttura originale, tutti dalla medesima revisione pubblica. Nessun recupero di codice da un salvataggio o da un URL al suo interno.

| Operazione | File in TOOLS/ | Altri requisiti |
|---|---|---|
| Calcoli matematici | math_lab.py, project_io.py | Solo libreria standard; nessuno schema per il solo calcolo |
| Salva/riprendi | project_io.py | SCHEMAS/project.schema.json, SCHEMAS/project-v02.schema.json, jsonschema |
| Motore regole | rule_engine.py, project_io.py | Gli stessi schemi e jsonschema |
| Audit/regressioni | playtest.py, rule_engine.py, project_io.py | Gli stessi schemi e jsonschema |
| Schede/talenti/espansioni | creative_tools.py, project_io.py | Gli stessi schemi e jsonschema |
| Kit | export_kit.py, creative_tools.py, project_io.py | Gli stessi schemi e jsonschema |

Se l’ambiente non consente di recuperare o eseguire questi file, continua con progettazione assistita, calcoli verificabili e salvataggio testuale copiabile, esplicitando il limite. Non inventare file, hash o simulazioni. Test pubblici sintetici: `python -m unittest discover -s design-lab/TESTS -p 'test_*.py' -v`. Non sono test con giocatori reali.

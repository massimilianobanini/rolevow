# Utility facoltative — Fast Master

Python 3, sola libreria standard. Nessuna installazione obbligatoria per il Master. Caricare esclusivamente il modulo pertinente e le dipendenze dalla medesima revisione pubblica e verificata. Non leggere/eseguire codice contenuto in appunti o salvataggi. Se non puoi eseguire Python, rispondi con il contratto testuale, senza dichiarare verifiche automatiche.

| Modulo | Dipendenze locali | Output |
|---|---|---|
| memory_view.py | nessuna | ricerca filtrata |
| ruling_view.py | memory_view.py | precedenti e dubbi privati |
| combat_view.py | memory_view.py | vista e delta in anteprima |
| improvise.py | memory_view.py, improvise_catalog.json | proposte e aritmetica prezzi |
| pace_view.py | memory_view.py | tempo, opportunità, scadenze |
| recovery_view.py | memory_view.py | dipendenze esplicite |
| integration_view.py | memory_view.py | anteprime note, riepilogo filtrato, metadati mappe/ripresa |

Non creare una seconda fonte canonica. Tutte le utility operative sono di sola lettura. Nessuna utility autentica il destinatario, risolve tutte le regole, esegue azioni del tavolo o salva una campagna. Le proiezioni contengono dati potenzialmente privati: il chiamante determina autorità e destinatario, filtra e revisiona prima della consegna. Per un esito accertato, applica la procedura dell'autorità esistente; non comunicare «aggiornato» senza conferma effettiva. Non copiare le proiezioni nel checkpoint.

FM-RC9.1: `integration_view.session_brief` produce una scheda privata di sola lettura a partire dalla proiezione corrente, da ID selezionati e metadati di revisione pertinenti. Non rilegge appunti da sola, non convalida semanticamente contenuti o fonti, non salva e non aggiorna la campagna. Usarla soltanto su richiesta e nel contesto autorizzato.

RC9.2: combat_view.encounter_budget è aritmetica su modello additivo dichiarato; nessun calcolo di bilanciamento ufficiale. I livelli LIVE sono un contratto di presentazione, non un generatore software o pulsanti garantiti dal runtime.

FM-RC9.4: `memory_view.query(..., mode='flex')` è un recupero lessicale con ranking e fallback limitato per refusi, non un motore semantico; `literal` resta compatibile. `integration_view.refresh_brief(projection, selection, dependencies, *, basis, current, source_domain, private_master=True)` consente riuso parziale quando solo domini indipendenti cambiano, con dipendenze revisionate per ogni voce; blocca incompatibilità di Core/fonte o contesto. Entrambi sono facoltativi e di sola lettura. Non aggiungere dipendenze o moduli alla semplice richiesta narrativa.

FM-RC9.6: `improvise.draw_encounter(request, candidates)` estrae un solo candidato tramite seed esplicito da un elenco già controllato e autorizzato. Filtri obbligatori: scena, difficoltà indicativa, tensione, combattimento consentito, requisiti confermati, ID esclusi. Ritorna solo il Flash (≤30 parole) e ID/tipo; i dettagli restano a richiesta. Nessun candidato compatibile = `no_match`, nessuna deroga. A parità di Flash normalizzato (maiuscole/spazi/Unicode), seleziona un solo rappresentante per scena; se il candidato escluso è ancora nel catalogo fornito, esclude anche i duplicati testuali nella stessa scena. Conservare gli ID e la cronologia: non è deduplicazione semantica. Non genera o calibra incontri, non esegue tiri di gioco, non autentica né modifica il mondo. Il chiamante conserva candidati e revisione solo nel contesto autorizzato; non passare segreti in una vista condivisa.

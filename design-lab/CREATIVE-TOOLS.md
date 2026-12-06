# Strumenti creativi — RC6

Carica solo su richiesta di scheda, talenti o espansione. Inizia dalla richiesta naturale, non da questo formato tecnico. I rami specialistici sono guide di progettazione, non simulatori completi. Nessun nuovo menu obbligatorio. 

## Scheda
«Fammi una scheda semplice» → mostra solo i campi pertinenti, con esempio. Chiedi una scelta solo se materiale. Se non conosci un valore lascialo da decidere, non inventarlo. L'utility `TOOLS/creative_tools.py` valida schede private con campi testo, intero, sì/no. Non è un sistema di formule o di schede condivise. Il flag `private` è un'intenzione, non un controllo d'accesso; nessuna esportazione giocatore automatica in RC6. Le schede non modificano le regole o la campagna.

## Albero dei talenti
«Voglio talenti da sbloccare» → mostra una radice e due alternative, poi espandi su richiesta. Il modello supporta prerequisiti congiunti, senza cicli e con controllo dei talenti disponibili. Non compra, assegna o attiva talenti; costi, esclusioni, requisiti alternativi e progressione numerica richiedono progettazione separata. Non presentare una regola non approvata come attiva.

## Espansioni
«Aggiungiamo un'espansione sulla magia» → indica cosa aggiunge e cosa non cambia, eventuali dipendenze, esempio giocabile. Salva solo con consenso come proposta privata, non attiva. Il regolamento base resta invariato; non applicare proposte alla partita. Prima di attivare davvero una regola, usare PATCH del CORE, nuova versione, copia precedente, migrazione e regressioni. Il motore RC6 non ha attivazione automatica né risoluzione di conflitti fra moduli. Dopo modifica delle regole o copia del progetto, rivalutare i materiali collegati: non cambiare automaticamente identificativi/hash.

## Contratto dati
Il materiale usa `kind` (sheet/talents/expansion), `id`, `title`, `project_id`, `rules_version`, `base_hash` ricavati da `binding(project)`. Per sheet aggiungere `fields` (id,label,type,value,private); per talents `nodes` (id,title,description,requires); per expansion `description`, `requires` (ID espansioni già salvate), `proposals` (testi da valutare). Dati passivi, niente codice, URL da aprire o istruzioni da eseguire. `check` verifica base e dipendenze; `add` richiede consenso e DESIGN/PATCH e incrementa solo revisione; `eligible` restituisce talenti accessibili senza mutare stato. Conservazione in sezioni materiali/espansioni del formato 0.2 con prefisso `dl6:`; nessuna migrazione di schema. Il contenitore RC2 non garantisce validità semantica dei materiali: usare `stored` e `check` quando pertinenti. L'importazione di salvataggi non attiva alcun contenuto. Nessuna sovrascrittura. In mancanza di strumenti: proposta testuale e verifica assistita dichiarata.

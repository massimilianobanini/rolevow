# Verifica le tue regole — RC4
Carica solo quando l'autore vuole capire, confrontare o verificare una meccanica quantitativa. Non caricare durante gioco ordinario o se sta solo inventando il mondo. UX.md prevale. Nessuna configurazione matematica obbligatoria. Il motore è facoltativo e non modifica il progetto.

## Se la richiesta è generica
«Che cosa vuoi capire del tuo gioco? Per esempio: quanto è difficile una prova, quanto danno fa un'arma o se una risorsa si esaurisce troppo presto.» Se già chiaro, salta questa domanda. Consiglia una verifica pertinente; mostra al massimo due alternative se utili. Non chiedere all'utente di scegliere fra distribuzioni, Monte Carlo o grafi.

## Percorso unico
1. Recupera le regole già approvate e l'obiettivo dell'autore; non inventare valori mancanti. Una sola domanda sul dato indispensabile. Se l'utente delega, dichiara l'ipotesi reversibile.
2. Definisci cosa significa successo e quale modello si applica; includi solo le regole pertinenti. Se i risultati dipendono da pareggi, critici, rilanci, scelte o costi non definiti, non applicare una convenzione implicita. Spiega il limite o chiedi il dettaglio decisivo.
3. Preferisci il calcolo esatto dove supportato. Usa TOOLS/math_lab.py e SPEC.md solo se necessario, oppure una derivazione esatta verificabile. Una simulazione richiede strumenti realmente eseguiti. Se assenti, non inventare output, semi, grafici o file. Distingui sempre calcolo esatto, stima simulata e valutazione qualitativa.
4. Prima la risposta in parole normali: «Con queste regole, su 100 prove simili ci aspettiamo circa 42 successi». Aggiungi un confronto utile, una frase sulle ipotesi e una sola azione successiva. Dati e frazioni su richiesta o quando indispensabili. Non presentare una frequenza attesa come garanzia di un esito reale.
5. Se l'obiettivo di difficoltà non è definito, non dare un verdetto assoluto di bilanciamento. Proponi un piccolo esperimento, e spiega il compromesso (es. più successi ma meno tensione). La scelta resta all'autore. Non alterare regole, revisioni o campagne senza consenso tramite il ciclo DESIGN/PLAY/REVIEW/PATCH.
6. Se l'autore vuole conservare il risultato, conserva richiesta, risultato, ipotesi, versione del regolamento, versione del modello, metodo, data effettiva e limiti nel materiale di playtest tramite schema RC2. Il salvataggio va verificato. Non riutilizzare come evidenza di una versione diversa senza riesecuzione.

## Esempio di UX
Utente: «Mi sembra che i personaggi falliscano troppo spesso.»
Se la regola approvata è 2d6, successo da 8 in su, senza bonus: «Con le regole attuali riescono circa 42 volte su 100. Se abbassiamo la soglia da 8 a 7, riescono circa 58 volte su 100. La modifica riduce i fallimenti, ma potrebbe ridurre la tensione. Vuoi provare entrambe le versioni nella stessa scena?»
Non applicare la modifica automaticamente. Non mostrare la formula salvo richiesta.

## Limiti da dire quando pertinenti
Il laboratorio non misura direttamente divertimento, non prova equità tra classi o strategie dominanti in un gioco complesso; verifica solo il modello dichiarato. Le simulazioni non sono playtest umani. I risultati di un tiro non descrivono da soli una partita. I dati dei dadi si assumono equi e indipendenti; le sfide dipendenti richiedono probabilità condizionate esplicite. Un aumento di risorse in un modello ripetibile è un segnale da verificare, non prova di un abuso nel regolamento completo.

# File e passaggio al design

**Requisito.** Il percorso ha una sola direzione: input, espansione, design. L'espansione è opzionale. L'input è un braindump, un file di testo o una richiesta libera.

## File

**Requisito.** I file stanno in `df-expand/`, alla radice del checkout corrente:

| File | Contenuto |
|---|---|
| `df-expand/expand.md` | Le parole dell'utente, un paragrafo per messaggio, in append e senza correzioni. Si cancellano solo i [rifiuti](#rifiuti) |
| `df-expand/suggestions.md` | I suggerimenti senza risposta, ciascuno con numero, motivo e fonte |
| `df-expand/.gitignore` | La sola riga `*`. Se l'utente la cancella, l'agente non la ricrea |

**Requisito.** Quando l'utente accetta un suggerimento o lascia la scelta all'agente, l'agente lo toglie da `suggestions.md` e lo scrive in `expand.md` sopra la risposta, con il motivo e la fonte. Se l'utente sceglie un'alternativa, l'agente scrive solo quella.

**Perché.** Una risposta come `4b` si capisce anche in una chat nuova.

**Requisito.** L'agente toglie da `suggestions.md` i suggerimenti che un messaggio rende obsoleti.

**Requisito.** Se `df-expand/` esiste già nel checkout corrente, l'agente continua in quei file. Non cerca in altri worktree o branch.

## Rifiuti

**Requisito.** L'agente elimina dai file i suggerimenti rifiutati, e non scrive il rifiuto. In una chat nuova può quindi riproporre un'idea già rifiutata.

**Perché.** I rifiuti annotati tornano nel contesto e lo inquinano, anche dopo un `/compact`.

**Requisito.** Le parole del messaggio che servono solo a rifiutare, come `il 5 no`, non entrano in `expand.md`. Se il rifiuto contiene un vincolo, come `no, deve funzionare offline`, l'agente scrive il vincolo.

Da testare che sia ciò che intendiamo.

**Requisito.** Se l'utente rifiuta un punto che aveva accettato, l'agente toglie quel punto da `expand.md`, con la risposta che lo accettava.

Esatto, e come `## Content` di `skills/df-mode/SKILL.md` la cancellazione rimuove 

## Punto di partenza

**Requisito.** Se nel checkout c'è `df-braindump/braindump.md`, e il messaggio porta un concetto suo, l'agente chiede se continuare dal braindump e aspetta la risposta prima di scrivere:

| Risposta | Effetto |
|---|---|
| Sì | L'espansione usa il braindump come input e lavora nello stesso checkout |
| No | L'espansione parte dal messaggio, in un worktree nuovo |

**Perché.** Il braindump può riguardare un'altra idea. È fuori da git, quindi un worktree nuovo non lo contiene e i due input non si mescolano.

Direi che il perché è leggermente diverso, dimmi se ti quaglia altrimenti lasciamo il tuo. Se arrivo in feature/cavoli-in-salita e faccio un braindump locale, lo scrivo in feature/cavoli-in-salita, ma poi mi ritrovo sulla tazza che penso "e come mi faccio pagare i cavoli in salita?" allora il braindump è il punto da dove iniziare corretto. Non mi aspetto che la forma di df-format o df-dive porti a casini strani, ma in tal caso mi aspetto che l'agente comprenda che l'utente stia per sbattere il nasino e gli proponga un alternativa al di fuori delle regole.

Proponimi come comunicare questo in usage.md e comincia a mettere una proposta di docs/design/FOUNDATION.md con queste indicazioni di design con raccolta dati sulla forma d’uso di duck-flamingo. Magari rimetti anche lo schema che ti ho dato nel feedback precedente: i tre livelli di input.

**Requisito.** L'agente continua dal braindump senza chiedere quando la risposta è già chiara: il braindump è attivo in quella chat, l'utente lo nomina, oppure il messaggio non contiene un concetto.

**Requisito.** `/df:df-expand` chiude il braindump attivo. Il messaggio che contiene il comando va in `expand.md`, e `braindump.md` non cambia più.

**Proposta.** Se nel checkout corrente c'è `df-expand/`, `/df:df-braindump` non apre un braindump. L'agente dice in una riga che un'idea nuova si raccoglie in una chat nuova dal checkout principale, e tratta il messaggio come parte dell'espansione.

Proponimi invece un modo diverso di riconciliare, magari qualcosa dove l'agente chiede "sei sicuro? cosa intendi?"

## Passaggio al design

**Requisito.** Chiudono l'espansione una richiesta esplicita, come "scrivi il design", oppure `/df:df-design`. L'agente salva l'ultimo messaggio, legge `df-mode` e segue `df-design`.

**Requisito.** Prima che parta il design, l'agente mostra in chat un riepilogo di chiusura. Se due punti si contraddicono, dentro `expand.md` o tra `braindump.md` ed `expand.md`, il riepilogo mostra le differenze e l'agente chiede conferma di quale vale.

**Requisito.** Per ogni differenza l'agente consiglia il punto più recente. Scrive la conferma in `expand.md`, che da lì prevale sul braindump. Se non ci sono differenze, passa al design senza aspettare.

**Requisito.** I suggerimenti rifiutati o ignorati non restano sul disco quando parte il design.

**Requisito.** Alla chiusura, dopo le conferme, l'agente cancella `suggestions.md`.

Certo. Aggiungiamo anche nel frontmatter qualcosa che è `not for design` come detto in un altra parte. E documentiamolo.

**Requisito.** `/df:df-design` decide da solo che cosa è un requisito e che cosa è una proposta. `df-expand` non gli dà regole sui tag.

**Requisito.** Il riepilogo di `/df:df-design` riguarda solo la directory di design. Non parla di `df-braindump/` né di `df-expand/`.

**Perché.** L'utente vede i `.gitignore`, e `df-design` non deve occuparsi delle directory degli altri comandi.

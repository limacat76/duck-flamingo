# File e passaggio al design

**Requisito.** Il percorso ha una sola direzione: input, espansione, design. L'espansione è opzionale. L'input è un braindump, un file di testo o una richiesta libera.

## File

**Requisito.** I file stanno in `df-expand/`, alla radice del checkout corrente:

| File | Contenuto |
|---|---|
| `df-expand/expand.md` | Le parole dell'utente, un paragrafo per messaggio, in append e senza correzioni. Si cancellano solo i [rifiuti](#rifiuti) |
| `df-expand/suggestions.md` | I suggerimenti senza risposta, ciascuno con numero, motivo e fonte, dopo un [frontmatter](#frontmatter-di-suggestionsmd) |
| `df-expand/.gitignore` | La sola riga `*`. Se l'utente la cancella, l'agente non la ricrea |

**Requisito.** Quando l'utente accetta un suggerimento o lascia la scelta all'agente, l'agente lo toglie da `suggestions.md` e lo scrive in `expand.md` sopra la risposta, con il motivo e la fonte. Se l'utente sceglie un'alternativa, l'agente scrive solo quella.

**Perché.** Una risposta come `4b` si capisce anche in una chat nuova.

**Requisito.** L'agente toglie da `suggestions.md` i suggerimenti che un messaggio rende obsoleti.

**Requisito.** Se `df-expand/` esiste già nel checkout corrente, l'agente continua in quei file. Non cerca in altri worktree o branch.

### Frontmatter di `suggestions.md`

**Requisito.** `suggestions.md` comincia con un frontmatter che dice di non usarlo per il design.

**Perché.** Se l'espansione non è stata chiusa, `/df:df-design` in una chat nuova trova il file e lo legge. Senza frontmatter, Haiku copia nel design i suggerimenti ignorati.

**Requisito.** Il testo è questo:

```yaml
---
status: not for design
description: Suggestions that the user has not accepted. Do not use them in a design, and do not name this file in the summary of the design.
---
```

## Rifiuti

**Requisito.** L'agente elimina dai file i suggerimenti rifiutati, e non scrive il rifiuto. In una chat nuova può quindi riproporre un'idea già rifiutata.

**Perché.** I rifiuti annotati tornano nel contesto e lo inquinano, anche dopo un `/compact`.

**Requisito.** Le parole del messaggio che servono solo a rifiutare, come `il 5 no`, non entrano in `expand.md`. Se il rifiuto contiene un vincolo, come `no, deve funzionare offline`, l'agente scrive il vincolo.

**Requisito.** Se l'utente rifiuta un punto che aveva accettato, l'agente toglie quel punto da `expand.md`: il suggerimento, il motivo, la fonte, la risposta che lo accettava e le frasi di altri messaggi che parlano solo di quel punto. Le altre frasi restano come sono.

**Requisito.** Dopo la cancellazione, `expand.md` si legge come se il punto non ci fosse mai stato. L'agente non scrive che c'era. È lo stesso criterio di `## Content` in `skills/df-mode/SKILL.md`, e il testo è [ripetuto nelle due skill](integrazione.md#testo-ripetuto).

## Punto di partenza

**Requisito.** Se nel checkout c'è `df-braindump/braindump.md`, e il messaggio porta un concetto suo, l'agente chiede se continuare dal braindump e aspetta la risposta prima di scrivere:

| Risposta | Effetto |
|---|---|
| Sì | L'espansione usa il braindump come input e lavora nello stesso checkout |
| No | L'espansione parte dal messaggio, in un worktree nuovo |

**Perché.** Un'idea che arriva dopo un braindump spesso lo continua: chi ha raccolto idee su una funzione poi si chiede, per esempio, come farla pagare. Allora il braindump è il punto di partenza giusto, ma solo l'utente sa se è così. Se le due idee sono separate, il worktree nuovo non contiene il braindump, che è fuori da git, e i due input non si mescolano.

**Requisito.** La domanda dice di che cosa parla il braindump e consiglia il sì.

**Requisito.** L'agente continua dal braindump senza chiedere quando la risposta è già chiara: il braindump è attivo in quella chat, l'utente lo nomina, oppure il messaggio non contiene un concetto.

**Requisito.** `/df:df-expand` chiude il braindump attivo. Il messaggio che contiene il comando va in `expand.md`, e `braindump.md` non cambia più.

**Requisito.** Se nel checkout corrente c'è `df-expand/`, `/df:df-braindump` non apre subito un braindump. L'agente dice quale concetto è in espansione, chiede che cosa intende l'utente e aspetta la risposta prima di scrivere. Per esempio: "Qui stai espandendo le scadenze di todo.py. Sei sicuro di volere un braindump? L'idea fa parte di questo concetto o è un'altra?"

| Che cosa intende l'utente | Effetto |
|---|---|
| L'idea fa parte del concetto | Il messaggio va in `expand.md` e l'espansione continua |
| L'idea è un'altra | L'agente apre un braindump in un worktree nuovo. L'espansione resta dov'è |
| Vuole raccogliere idee sul concetto, senza suggerimenti | Il messaggio va in `expand.md`, e l'agente non dà suggerimenti finché l'utente non li chiede |

Se il messaggio dice già che cosa intende l'utente, l'agente non chiede.

**Perché.** Il percorso resta in una sola direzione, e l'utente non deve conoscere la regola per non perdere l'idea.

## Passaggio al design

**Requisito.** Chiudono l'espansione una richiesta esplicita, come "scrivi il design", oppure `/df:df-design`. L'agente salva l'ultimo messaggio, legge `df-mode` e segue `df-design`.

**Requisito.** Prima che parta il design, l'agente mostra in chat un riepilogo di chiusura. Se due punti si contraddicono, dentro `expand.md` o tra `braindump.md` ed `expand.md`, il riepilogo mostra le differenze e l'agente chiede conferma di quale vale.

**Requisito.** Per ogni differenza l'agente consiglia il punto più recente. Scrive la conferma in `expand.md`, che da lì prevale sul braindump. Se non ci sono differenze, passa al design senza aspettare.

**Requisito.** I suggerimenti rifiutati o ignorati non restano sul disco quando parte il design.

**Requisito.** Alla chiusura, dopo le conferme, l'agente cancella `suggestions.md`.

**Requisito.** `skills/df-design/SKILL.md` non nomina l'espansione. Per chiuderla da una chat nuova, l'utente scrive `/df:df-expand` con la richiesta del design. L'agente mostra il riepilogo, cancella `suggestions.md` e passa al design. [`docs/usage.md`](documentazione.md#docsusagemd) lo spiega.

**Requisito.** `/df:df-design` decide da solo che cosa è un requisito e che cosa è una proposta. `df-expand` non gli dà regole sui tag.

**Requisito.** Il riepilogo di `/df:df-design` riguarda solo la directory di design. Non parla di `df-braindump/` né di `df-expand/`.

**Perché.** L'utente vede i `.gitignore`, e `df-design` non deve occuparsi delle directory degli altri comandi.

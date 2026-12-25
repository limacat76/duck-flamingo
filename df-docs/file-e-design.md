# File e passaggio al design

## File

**Proposta.** I file stanno in `df-expand/`, alla radice del checkout corrente:

| File | Contenuto |
|---|---|
| `df-expand/expand.md` | Le parole dell'utente, un paragrafo per messaggio, solo in append e senza correzioni |
| `df-expand/suggestions.md` | I suggerimenti senza risposta, ciascuno con numero, motivo e fonte |
| `df-expand/.gitignore` | La sola riga `*`. Se l'utente la cancella, l'agente non la ricrea |

**Proposta.** Quando l'utente risponde a un suggerimento, l'agente lo toglie da `suggestions.md` e lo scrive in `expand.md` sopra la risposta. Per le alternative scrive quella scelta. Scrive anche il motivo e la fonte, e conserva i suggerimenti rifiutati insieme al rifiuto.

**Perché.** Una risposta come `4b` si capisce anche in una chat nuova, e l'agente non ripropone quello che l'utente ha rifiutato.

**Proposta.** L'agente toglie da `suggestions.md` i suggerimenti che un messaggio rende obsoleti.

**Proposta.** Se `df-expand/` esiste già nel checkout corrente, l'agente continua in quei file. Non cerca in altri worktree o branch.

## Punto di partenza

**Proposta.** Il concetto viene dal messaggio, da un file che l'utente indica, da un braindump o da un punto di un design esistente. Se nel checkout c'è `df-braindump/braindump.md`, l'agente lo legge e continua lì, senza aprire un worktree.

**Perché.** Il braindump è fuori da git, quindi un worktree nuovo non lo conterrebbe.

**Proposta.** `/df:df-expand` durante un braindump lo chiude, e l'espansione comincia da lì. `/df:df-braindump` durante un'espansione fa l'inverso. In entrambi i casi l'ultimo messaggio va nei file del comando nuovo.

## Passaggio al design

**Proposta.** Chiudono l'espansione una richiesta esplicita, come "scrivi il design", oppure `/df:df-design`. L'agente salva l'ultimo messaggio, legge `df-mode` e segue `df-design`.

**Proposta.** `/df:df-design` legge `expand.md` e non legge `suggestions.md`. Dà a ogni punto questo tag:

| In `expand.md` | Nel design |
|---|---|
| Un punto dell'utente, o un suggerimento accettato | Requisito, con il motivo del suggerimento come Perché |
| Una scelta lasciata all'agente, come "fai tu" | Proposta |
| Un suggerimento rifiutato | Niente |

I suggerimenti ignorati restano fuori dal design, anche quando l'agente li ricorda dalla chat. Dove il design ha bisogno di quella risposta, l'agente scrive una proposta.

**Proposta.** Se due punti si contraddicono, vale l'ultimo. Se ci sono sia `braindump.md` sia `expand.md`, vale `expand.md`.

**Proposta.** Il riepilogo di `/df:df-design` avvisa che `df-expand/` esiste solo in quel checkout e che si perde quando il worktree viene rimosso.

# Convenzioni git

**Requisito.** Le skill sono agnostiche rispetto alle convenzioni git del progetto e non le sovrascrivono.

**Requisito.** Nessuna skill dice su quale branch fare commit, e nessuna vieta di creare un branch. La regola "Commit on the current branch, even when it is the default branch [...]" esce da `skills/df-mode/SKILL.md`.

**Requisito.** Al suo posto, la sezione "Commits" di `df-mode` comincia con questa frase:

```text
Follow the git conventions of the project and of the user for branches, commit messages, and pushes. The rules below apply where those conventions say nothing.
```

**Requisito.** Le altre regole sui commit si dividono così:

| Regola di `df-mode` | Se il progetto ha una convenzione diversa |
|---|---|
| Non fare push | Vale la convenzione |
| Messaggio `design: <subject>` | Vale la convenzione, e il messaggio contiene comunque `design:`, per esempio `SHOP-12 design: add the CSV export` |
| Messaggio `feedback` per le modifiche dell'utente | Vale la convenzione, e il messaggio contiene la parola `feedback` ma non `design:` |
| Commit solo dei file di Duck Flamingo, con i percorsi passati a git | La regola resta: protegge le altre modifiche dell'utente |

**Requisito.** `/df:df-feedback` riconosce i commit dell'agente perché il messaggio contiene `design:`, in qualunque posizione.

**Perché.** Con un prefisso imposto dal progetto, il messaggio non comincia con `design:` e l'agente scambierebbe un suo commit per feedback.

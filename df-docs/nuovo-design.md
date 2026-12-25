# Apertura di un nuovo design

**Requisito.** Quando l'utente apre un nuovo design, Duck Flamingo suggerisce un worktree con un branch nuovo e scrive il design lì.

**Requisito.** Un design è nuovo quando la directory di design non esiste o non contiene `README.md`. Vale anche se `~/.duck-flamingo/projects.md` ha già una riga per il progetto. Anche un [dive](dive.md) apre un nuovo design.

**Requisito.** Il suggerimento sta nello stesso messaggio che chiede la directory, così l'utente risponde una volta sola. Se la directory è già nota, l'agente chiede solo del worktree. L'agente aspetta la risposta prima di scrivere. Il [braindump](braindump.md#worktree-e-git) segue una regola sua.

**Requisito.** L'agente non suggerisce il worktree in questi casi:

| Caso | Che cosa fa |
|---|---|
| L'utente ha già chiesto o rifiutato il worktree nel comando | Segue il comando |
| La sessione è già in un worktree collegato e il design non è un dive | Scrive lì |
| Il progetto non è sotto git | Scrive nella directory del progetto |
| La directory di design è fuori dal repository | Scrive in quella directory |

**Requisito.** Il nome del branch segue la convenzione del progetto. Se non c'è, l'agente propone `design/<nome>`. Il suggerimento mostra il nome del branch e il percorso del worktree.

**Requisito.** L'agente crea il worktree con lo strumento del suo ambiente, se ne ha uno, altrimenti con `git worktree add`. Il riepilogo finale dice il percorso e il branch, perché l'utente deve aprire lì la chat dell'implementazione.

**Requisito.** Se l'utente rifiuta il worktree, valgono le [convenzioni git](git.md) sul branch corrente.

## Directory ricordata

**Requisito.** In `~/.duck-flamingo/projects.md`, una directory di design dentro il repository si scrive come percorso relativo alla radice. L'agente la cerca nel worktree corrente. Una directory fuori dal repository resta un percorso assoluto.

```text
/Users/me/work/shop: design-notes
/Users/me/work/blog: /Users/me/designs/blog
```

**Perché.** Tutti i worktree usano la stessa riga. Con un percorso assoluto, un agente in un worktree scriverebbe nel checkout principale.

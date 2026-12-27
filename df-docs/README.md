# Duck Flamingo: un worktree per chi implementa

> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto.

Il `README.md` di ogni design incoraggia chi implementa a lavorare in un worktree locale, e dice come riportare il codice sul branch del design e aprire la pull request da lì.

Leggi in quest'ordine:

1. [La sezione per chi implementa](sezione-implementazione.md)
2. [Eval, documentazione e versione](eval-e-documentazione.md)
3. [Domande aperte](open-questions.md)

## Per chi implementa

Design branch: `design/implementer-worktree`

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta.

Le sessioni di eval sono l'eccezione: segui `docs/architecture/EVALS.md`, che dice quando fermarti e chiedere.

Puoi creare un nuovo worktree con un suo branch locale, ed è una buona idea ogni volta che il checkout corrente ti bloccherebbe. Parti dall'ultimo commit del branch del design, e non fare push del branch locale. Alla fine fai il merge del codice nel branch del design, esegui lì i test, rimuovi la directory del design, fai push del branch del design e apri la pull request da quel branch.

Non cancellare il worktree e il branch locale. Nel riepilogo finale indica il percorso e i comandi per rimuoverli: `git worktree remove <path>` e `git branch -d <branch>`.

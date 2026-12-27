# Duck Flamingo: un worktree per chi implementa

> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto.

> Puoi implementarlo in un nuovo worktree locale che parte da `design/implementer-worktree`. Riporta il codice su `design/implementer-worktree` con un merge, e apri la pull request da lì.

Il `README.md` di ogni design dice in una riga che chi implementa può lavorare in un worktree locale, e su quale branch riportare il codice. Una dive ha una riga sua. Un design contiene solo ciò che si deve fare.

Leggi in quest'ordine:

1. [Il worktree di chi implementa](worktree-di-chi-implementa.md)
2. [La riga delle dive](dive.md)
3. [Il contenuto di un design](contenuto-del-design.md)
4. [Eval, documentazione e versione](eval-e-documentazione.md)
5. [Domande aperte](open-questions.md)

## Per chi implementa

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta.

Le sessioni di eval sono l'eccezione: segui `docs/architecture/EVALS.md`, che dice quando fermarti e chiedere.

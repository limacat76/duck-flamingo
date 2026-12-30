# Duck Flamingo: regole di revisione, setup e proposte alternative

> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto.

> Puoi implementarlo in un nuovo worktree locale che parte da `design/review-rules`. Riporta il codice su `design/review-rules` con un merge, e apri la pull request da lì.

I perché e i perché no dell'utente diventano poche regole che sopravvivono al design, e un revisore le usa per valutare ogni pull request. Un setup prepara il progetto, un altro attiva la revisione, e una nuova skill scrive più design alternativi fra cui scegliere.

Leggi in quest'ordine:

1. [Le regole](regole.md)
2. [I due livelli](livelli.md)
3. [La revisione](revisione.md)
4. [Il setup](setup.md)
5. [Gli script Python](script.md)
6. [La skill `/df:df-suggest`](df-suggest.md)
7. [Eval, documentazione e versione](eval-e-documentazione.md)
8. [Le regole di questo repository](regole-del-repository.md)
9. [Domande aperte](open-questions.md)

## Per chi implementa

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta.

Le sessioni di eval sono l'eccezione: segui `docs/architecture/EVALS.md`, che dice quando fermarti e chiedere.

Prima di togliere `df-docs/` e aprire la pull request, segui [La prima revisione](regole-del-repository.md#la-prima-revisione).

## Handoff

I file di handoff sono in [`streams/`](../../../../streams/), nel checkout principale del repository. Git ignora quella directory.

# Duck Flamingo: regole di revisione, setup e proposte alternative

> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto.

> Puoi implementarlo in un nuovo worktree locale che parte da `design/review-rules`. Riporta il codice su `design/review-rules` con un merge, e apri la pull request da lì.

I perché e i perché no dell'utente diventano regole, e un revisore scettico le usa per valutare design e implementazione prima della pull request. Un setup prepara il progetto, e una nuova skill scrive più design alternativi fra cui scegliere.

Leggi in quest'ordine:

1. [Le regole](regole.md)
2. [La revisione](revisione.md)
3. [Il setup](setup.md)
4. [La skill `/df:df-suggest`](df-suggest.md)
5. [Eval, documentazione e versione](eval-e-documentazione.md)
6. [Domande aperte](open-questions.md), con la scelta fra le cinque alternative:
   1. [Solo macchina locale](proposals/1-solo-macchina-locale.md)
   2. [Regole nel progetto](proposals/2-regole-nel-progetto.md)
   3. [Regole nel design](proposals/3-regole-nel-design.md)
   4. [Due livelli](proposals/4-due-livelli.md)
   5. [Revisione in pipeline](proposals/5-revisione-in-pipeline.md)

## Per chi implementa

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta.

Le sessioni di eval sono l'eccezione: segui `docs/architecture/EVALS.md`, che dice quando fermarti e chiedere.

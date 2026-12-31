# Handoff fuori dalla fase di design, promemoria e regole

> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto.

> Puoi implementarlo in un nuovo worktree locale che parte da `design/handoff-and-reminders`. Riporta il codice su `design/handoff-and-reminders` con un merge, e apri la pull request da lì.

`/df:df-handoff` funziona anche fuori dalla fase di design e lascia continuare il lavoro della chat. Le skill delle regole spiegano che un'istruzione in `AGENTS.md` e una regola di review servono tutte e due, e `/df:df-rules` propone la riga per `AGENTS.md` insieme alla regola.

Leggi in quest'ordine:

1. [`/df:df-handoff` in fase di design e fuori](handoff.md)
2. [Ripartire dal design](ripartire-dal-design.md)
3. [Lo script Python](script-python.md)
4. [Promemoria e regola](promemoria-e-regola.md)
5. [Eval, documentazione e versione](eval-e-documentazione.md)
6. [Domande aperte](open-questions.md)

## Per chi implementa

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta.

Le sessioni di eval sono l'eccezione: segui `docs/architecture/EVALS.md`, che dice quando fermarti e chiedere.

Non leggere le regole prima della fine dell'implementazione. Se una scelta sembra strana o qualcosa sembra mancare, cerca il motivo nei nomi dei file delle regole, in `df-docs/rules/`, `.duck-flamingo/rules/` e `~/.duck-flamingo/rules/duck-flamingo/`. Apri solo il file che risponde alla tua domanda, e nomina il suo codice nella risposta.

Prima di togliere `df-docs/` e aprire la pull request, esegui `/df:df-grade` e chiedi all'utente quali regole tenere e dove. Proponi di tenere al massimo la più importante.

## Handoff

I file di handoff sono in [`streams/future-tasks/`](../../../../streams/future-tasks/), nel checkout principale del repository. Git ignora quella directory.

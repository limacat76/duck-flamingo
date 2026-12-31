# ddt 0.1.2

> Rimuovi `df-docs/` prima di aprire la pull request. Questi documenti sono il design di lavoro, non la documentazione del prodotto.

> Puoi implementarlo in un nuovo worktree locale che parte da `design/ddt-0.1.2`. Riporta il codice su `design/ddt-0.1.2` con un merge, e apri la pull request da lì.

Il plugin `ddt` passa alla versione 0.1.2.

Leggi in quest'ordine:

1. [La versione di ddt](versione.md)
2. [Domande aperte](open-questions.md)

## Per chi implementa

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta.

Non leggere le regole prima della fine dell'implementazione. Se una scelta sembra strana o qualcosa sembra mancare, cerca il motivo nei nomi dei file delle regole, in `df-docs/rules/`, `.duck-flamingo/rules/` e `~/.duck-flamingo/rules/duck-flamingo/`. Apri solo il file che risponde alla tua domanda, e nomina il suo codice nella risposta.

Prima di togliere `df-docs/` e aprire la pull request, esegui `/df:df-grade` e chiedi all'utente quali regole tenere e dove. Proponi di tenere al massimo la più importante.

## Handoff

I file di handoff sono in [`streams/future-tasks/`](../../../../streams/future-tasks/), nel checkout principale del repository. Git ignora quella directory.

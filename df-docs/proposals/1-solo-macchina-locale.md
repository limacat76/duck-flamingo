# 1. Solo macchina locale

> Non implementare questo file. È un'alternativa, e la scelta è in [`open-questions.md`](../open-questions.md#1-quale-delle-cinque-alternative).

Le regole sono un quaderno personale nella home. Il repository del progetto non cambia.

**Proposta.** Le regole stanno in `~/.duck-flamingo/rules/<progetto>/`. `review.md` ha una colonna in più con questa directory, così due progetti con lo stesso nome restano separati.

**Proposta.** Le regole durano da un design all'altro, finché l'utente le elimina. Tutti i worktree del progetto usano le stesse.

**Proposta.** La revisione gira sulla macchina dell'utente, con `/df:df-grade`.

**Proposta.** Il setup propone `git init` in `~/.duck-flamingo/`. Se l'utente accetta, le skill fanno lì un commit a ogni cambio di regola.

**Perché.** Fuori da git, una regola riscritta male è persa.

## Consumer: una persona, piano da 20 dollari

- Funziona subito, anche nei repository di altri, perché la pull request non contiene file in più.
- Le regole si accumulano, e con loro il consumo di ogni revisione.
- Un computer nuovo, o una sessione in cloud, parte senza regole.

## Corporate: un team

- Ognuno ha le sue regole, quindi lo stesso branch può ricevere due voti diversi.
- Un perché detto da una persona resta sulla sua macchina.

## Limiti

- Il voto vale per chi lo ha chiesto, e un collega non può rifarlo.

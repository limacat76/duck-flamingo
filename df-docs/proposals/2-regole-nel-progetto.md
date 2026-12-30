# 2. Regole nel progetto

> Non implementare questo file. È un'alternativa, e la scelta è in [`open-questions.md`](../open-questions.md#1-quale-delle-cinque-alternative).

Le regole sono file del repository, come i test. Chi clona il progetto le riceve.

**Proposta.** Le regole stanno in `.duck-flamingo/rules/`, sotto git. `.duck-flamingo/review.md` dice che la revisione è attiva. Nella home restano la directory del design e il modello del revisore.

**Proposta.** L'opt-in è del progetto: lo attiva una persona, e vale per tutti dopo il merge.

**Proposta.** I commit `design:` comprendono anche `.duck-flamingo/`. Quando `df-docs/` viene rimossa, le regole restano ed entrano nella pull request, dove i colleghi le leggono come il codice.

**Proposta.** La revisione gira sulla macchina di chi apre la pull request, con `/df:df-grade`. Per ogni regola non verificabile perché la sua parte non esiste più, l'esito propone di eliminarla.

## Consumer: una persona, piano da 20 dollari

- Le regole seguono il repository su ogni computer e nelle sessioni in cloud.
- Nei repository di altri, la pull request contiene file che il progetto non ha chiesto.
- Ogni revisione rilegge tutte le regole accumulate, e consuma di più a ogni design.

## Corporate: un team

- Tutti hanno le stesse regole, con autore e data in git.
- Il team discute una regola nella pull request che la introduce.
- Due persone con modelli diversi possono avere giudizi diversi sulla stessa regola.

## Limiti

- Una regola è una piccola specifica che resta nel repository, e può invecchiare. Il `README.md` del plugin presenta Duck Flamingo come l'opposto delle specifiche che restano, quindi deve spiegare la differenza.
- I motivi dell'utente diventano leggibili a chiunque veda il repository.

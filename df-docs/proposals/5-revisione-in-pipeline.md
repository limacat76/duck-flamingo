# 5. Revisione in pipeline

Questa è carina, ma facciamola in seguito. /df-handoff segnala su master

> Non implementare questo file. È un'alternativa, e la scelta è in [`open-questions.md`](../open-questions.md#1-quale-delle-cinque-alternative).

Le regole stanno nel progetto, e la revisione gira nella CI, uguale per tutti.

**Proposta.** Le regole stanno in `.duck-flamingo/rules/`, sotto git. `.duck-flamingo/review.md` contiene anche il modello del revisore, unico per il progetto.

**Proposta.** Il setup mostra e poi scrive un workflow di GitHub Actions che avvia l'harness senza interfaccia. Spiega anche quale segreto configurare per l'accesso.

**Proposta.** `/df:df-grade` avvia il workflow sul branch già inviato al server, aspetta l'esito e lo mostra. Una revisione parte solo con questo comando.

**Perché.** Una revisione a ogni push costerebbe anche quando il lavoro è a metà.

**Proposta.** L'esito diventa uno stato sul commit. Il team può renderlo obbligatorio per il merge nelle impostazioni del repository.

**Proposta.** Se `df-docs/` è già stata rimossa, il revisore legge il design dall'ultimo commit che la contiene, e il codice dal commit più recente.

## Consumer: una persona, piano da 20 dollari

- La CI può usare l'abbonamento, con un token creato da `claude setup-token`. La revisione consuma allora gli stessi limiti del lavoro.
- Una persona sola deve configurare un workflow e un segreto per avere lo stesso voto che avrebbe in locale.

## Corporate: un team

- Stesso modello, stesse regole e stesso ambiente per ogni branch.
- Il costo va su una chiave API dell'organizzazione. La [documentazione di Claude Code](https://code.claude.com/docs/en/github-actions) sconsiglia di condividere il token di un abbonamento, perché è legato a una persona.
- È l'unica alternativa in cui il team può rendere obbligatorio il voto.

## Limiti

- Funziona solo su GitHub, con GitHub Actions attivo.
- Ha più parti da mantenere: il workflow, il segreto e la versione dell'harness.
- Come nella 2, le regole restano nel repository e possono invecchiare.

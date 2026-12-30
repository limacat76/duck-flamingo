# 4. Due livelli

> Non implementare questo file. È un'alternativa, e la scelta è in [`open-questions.md`](../open-questions.md#1-quale-delle-cinque-alternative).

Le regole personali stanno nella home, quelle condivise nel progetto. Una regola nasce in un livello e può passare all'altro.

**Proposta.** I due livelli sono `~/.duck-flamingo/rules/<progetto>/` e `.duck-flamingo/rules/`, quest'ultimo sotto git. Il setup sceglie il livello in cui nasce una regola: personale per chi lavora da solo, condiviso per un team.

**Proposta.** L'utente può indicare il livello mentre parla, per esempio "questa vale per tutti" o "questa solo per me". `/df:df-setup` sposta una regola da un livello all'altro.

**Proposta.** La revisione legge entrambi i livelli. Se due regole si contraddicono, vale quella condivisa, e l'esito segnala il contrasto.

**Proposta.** Una persona può sospendere una regola condivisa sulla propria macchina. L'esito elenca le regole sospese, anche nella descrizione della pull request.

## Consumer: una persona, piano da 20 dollari

- Usa solo il livello personale, e il repository non cambia.
- Può condividere una regola il giorno in cui arriva un collaboratore.

## Corporate: un team

- Il team ha una base comune, e ognuno aggiunge le proprie regole.
- Un motivo riservato resta nel livello personale.

## Limiti

- È l'alternativa con più testo nelle skill: due posti, una precedenza e uno spostamento.
- Le regole si accumulano in entrambi i livelli.
- Quando un giudizio sorprende, bisogna capire da quale livello viene la regola.

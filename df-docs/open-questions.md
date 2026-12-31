# Domande aperte

## 1. Un handoff mentre si implementa un design

Chi implementa un design in una chat nuova ha `df-docs/` nel checkout. Se chiede un handoff, il design c'è, quindi parte `df-mode` e la chat smette di scrivere codice. Deve andare così?

**Proposta.** Quando la chat sta implementando il design, le regole di `df-mode` valgono solo per l'handoff: l'argomento esce dal design, il commit li contiene tutti e due, e poi l'implementazione continua.

## 2. Quali argomenti copre l'handoff senza un design

**Proposta.** Gli argomenti nati in chat e i bug trovati durante un altro lavoro. Il passaggio dello stato di una sessione, con la lista delle cose da fare, resta agli strumenti che già lo gestiscono.

## 3. `/df:df-rules` propone anche il promemoria

Quando crea una regola, `/df:df-rules` deve proporre la riga corrispondente per `AGENTS.md`?

**Proposta.** Sì, nel riepilogo finale e con il testo della riga, quando valgono tutte e due le condizioni: la regola è condivisa, e il file di istruzioni del progetto non dice già la stessa cosa. La skill scrive la riga solo dopo il sì dell'utente. Durante un design, la riga diventa una proposta nei documenti col rimando esplicito alla regola.

## 4. Il budget degli eval

Cambiano `df-handoff`, `df-rules` e `df-mode`. Un giro completo è di 36 sessioni, 12 casi per tre volte, più una sessione di prova per ognuno dei tre casi nuovi. A circa 0,15 $ l'una sono circa 6 $, e il limite è 5 $ per branch.

**Requisito.** Il limite per questo branch sale a 8 $, che lasciano spazio per ripetere il giro di una skill.

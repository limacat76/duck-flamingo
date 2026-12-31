# Domande aperte

## 1. Un handoff mentre l'implementazione è in corso

Il codice fa solo una parte di quello che il design chiede, e l'argomento dell'handoff è nella parte che manca. Se resta nel design, chi implementa lo costruisce lo stesso, oppure `/df:df-grade` lo segnala come mancante. Che cosa fa la skill?

**Proposta.** Toglie l'argomento dal design e fa un commit solo con il design e il file di handoff, senza avviare `df-mode`. Poi l'implementazione continua. Se il codice dell'argomento c'è già, come per un bug trovato in una parte finita, scrive solo il file.

Aspetta, in questo caso solo se l'utente sta chiedendo l'handoff di una parte di design già implementata a metà oppure che si è trovata essere troppo problematica, corretto?

## 2. Quali argomenti copre l'handoff fuori dalla fase di design

**Requisito.** Gli argomenti nati in chat e i bug trovati durante un altro lavoro. Il passaggio dello stato di una sessione, con la lista delle cose da fare, resta agli strumenti che già lo gestiscono.

## 3. `/df:df-rules` propone anche il promemoria

Quando crea una regola, `/df:df-rules` deve proporre la riga corrispondente per `AGENTS.md`?

**Requisito.** Sì, nel riepilogo finale e con il testo della riga, quando valgono tutte e due le condizioni: la regola è condivisa, e il file di istruzioni del progetto non dice già la stessa cosa. La skill scrive la riga solo dopo il sì dell'utente. Durante un design, la riga diventa una proposta nei documenti col rimando esplicito alla regola.

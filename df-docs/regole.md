# Le regole

**Requisito.** Nei progetti con la revisione attiva, `/df:df-design` e `/df:df-feedback` creano una regola quando l'utente indica un perché, un perché no, o una strada scartata a prescindere.

**Requisito.** Un argomento che passa a un handoff non crea una regola.

Dove stanno le regole e quanto durano dipende dall'[alternativa scelta](open-questions.md#1-quale-delle-cinque-alternative).

## Che cosa crea una regola

**Proposta.** Il confine è questo:

| L'utente dice | Regola |
|---|---|
| "Esporta in CSV, così apro le attività in un foglio di calcolo" | Perché: il file si apre in un foglio di calcolo |
| "Niente cache, due terminali mostrerebbero liste diverse" | Perché no: nessuna cache delle attività |
| "Niente database, punto" | Strada scartata, senza motivo |
| "Non adesso, ne riparliamo" | Nessuna: è un handoff |
| "No, stampalo sullo schermo e non su file" | Nessuna: il nuovo requisito dice già tutto |
| "ok" sotto una proposta che ha un perché scritto dall'agente | Nessuna: il motivo non viene dall'utente |

**Proposta.** Il riassunto in chat elenca le regole create, cambiate ed eliminate, ognuna in una riga.

**Perché.** L'utente corregge subito una regola capita male, prima che il revisore la usi.

## Il file di una regola

**Proposta.** Ogni regola è un file, nella lingua del design. Il nome del file dice il contenuto, per esempio `nessuna-cache-delle-attivita.md`:

```markdown
> Solo per il revisore. Non usare questo file per scrivere il design o il codice.

Tipo: perché no
Regola: `todo.py` legge le attività da `tasks.json` a ogni comando.
Motivo: con una cache, due terminali mostrerebbero liste diverse.
Verifica: cerca nel codice uno stato che sopravvive fra due comandi. Aggiungi un'attività da un terminale e controlla che l'altro la mostri.
```

| Campo | Contenuto |
|---|---|
| Tipo | `perché`, `perché no` o `strada scartata` |
| Regola | Che cosa deve essere vero |
| Motivo | Le ragioni dell'utente. Senza una ragione dell'utente, il campo manca |
| Verifica | Come il revisore la controlla. La scrive l'agente |
| Attiva | `no` se l'utente ha sospeso la regola. Altrimenti il campo manca |

**Perché.** Con un file per regola, due persone che lavorano insieme non modificano lo stesso file.

## Chi legge le regole

**Proposta.** I documenti del design contengono solo ciò che si deve fare. Il testo di un perché no o di una strada scartata sta solo nella regola, e lo legge il revisore.

**Perché.** Una nota su una strada scartata mette quell'idea davanti a chi implementa.

**Proposta.** Prima di scrivere una proposta o una domanda, l'agente del design legge i nomi dei file delle regole e lascia fuori le strade già scartate. Apre un file solo per cambiarlo.

## Quando una regola cambia

**Proposta.** Un feedback che contraddice una regola la riscrive o la elimina, nello stesso commit del design se la regola è nello stesso repository.

**Proposta.** Quando un argomento passa a un handoff, le sue regole diventano testo del file di handoff.

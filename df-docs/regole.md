# Le regole

**Requisito.** Una regola ricorda perché una scelta è stata fatta, o perché no, e le pull request successive vengono controllate con quella regola.

**Requisito.** Le regole sono poche e semplici. Un perché può restare solo nel design, senza diventare una regola.

**Requisito.** Nei progetti con la revisione attiva, `/df:df-design` e `/df:df-feedback` creano le regole dai perché, dai perché no e dalle strade scartate a prescindere che l'utente indica.

**Requisito.** Un argomento che passa a un handoff non crea una regola.

## Che cosa crea una regola

**Proposta.** Un motivo dell'utente diventa una regola se una pull request successiva può contraddirlo senza accorgersene. Il confine è questo:

| L'utente dice | Regola |
|---|---|
| "Esporta in CSV, così apro le attività in un foglio di calcolo" | Perché: il file si apre in un foglio di calcolo |
| "Niente cache, due terminali mostrerebbero liste diverse" | Perché no: nessuna cache delle attività |
| "Niente database, punto" | Strada scartata, senza motivo |
| "Chiama il comando `done`, è più corto" | Nessuna: il motivo resta nel design |
| "Non adesso, ne riparliamo" | Nessuna: è un handoff |
| "No, stampalo sullo schermo e non su file" | Nessuna: il nuovo requisito dice già tutto |
| "ok" sotto una proposta che ha un perché scritto dall'agente | Nessuna: il motivo non viene dall'utente |

**Proposta.** Il riassunto in chat elenca le regole create, cambiate ed eliminate, ognuna in una riga.

**Perché.** L'utente corregge subito una regola capita male, prima che il revisore la usi.

## Il file di una regola

**Requisito.** Una regola ha la stessa forma nel design e dopo il design.

**Requisito.** Una regola può avere un link a una pagina web o a un ticket.

**Proposta.** Ogni regola è un file, nella lingua del design. Il nome del file ha il codice e il contenuto, per esempio `SHOP-2-nessuna-cache-delle-attivita.md`:

```markdown
> Per chi rivede una pull request, e per chi cerca il perché di una scelta. Non copiare questo testo nel design.

Tipo: perché no
Regola: `todo.py` legge le attività da `tasks.json` a ogni comando.
Motivo: con una cache, due terminali mostrerebbero liste diverse.
Link: https://board.example.com/SHOP-118
Verifica: cerca nel codice uno stato che sopravvive fra due comandi. Aggiungi un'attività da un terminale e controlla che l'altro la mostri.
```

| Campo | Contenuto |
|---|---|
| Tipo | `perché`, `perché no` o `strada scartata` |
| Regola | Che cosa deve essere vero |
| Motivo | Le ragioni dell'utente. Senza una ragione dell'utente, il campo manca |
| Link | Una pagina web o un ticket con il contesto. Senza un link dell'utente, il campo manca |
| Verifica | Come il revisore la controlla. La scrive l'agente |
| Attiva | `no` se la regola è sospesa. Altrimenti il campo manca |

**Perché.** Con un file per regola, due persone che lavorano insieme non modificano lo stesso file.

**Proposta.** Il codice è il prefisso del progetto, scelto nel [setup](setup.md#il-comando), con il primo numero libero. Se due branch usano lo stesso numero, l'esito della revisione lo segnala, e la regola arrivata per ultima prende il numero successivo.

**Perché.** Un codice breve si cita in una risposta o in una pull request.

## Chi legge le regole

**Requisito.** Una regola ricorda il motivo di una scelta anche a chi implementa. Alla domanda "Perché l'autenticazione a due fattori non ha una cache con endpoint pubblici?", la risposta è "Viola SARCAVOLO-2".

**Proposta.** Il testo di un perché no o di una strada scartata sta solo nella regola. I documenti del design contengono solo ciò che si deve fare.

**Perché.** Una nota su una strada scartata mette quell'idea davanti a chi implementa.

**Proposta.** Con la revisione attiva, la sezione per chi implementa nel `README.md` del design dice: "Se una scelta ti sembra strana o mancante, cerca il motivo nei nomi dei file delle regole", con i percorsi delle [directory](livelli.md#dove-stanno). Chi implementa apre solo il file che risponde alla sua domanda, e nella risposta cita il codice.

**Proposta.** Prima di scrivere una proposta o una domanda, l'agente del design legge i nomi dei file delle regole e lascia fuori le strade già scartate. Apre un file solo per cambiarlo.

## Quando una regola cambia

**Proposta.** Un feedback che contraddice una regola la riscrive o la elimina, nello stesso commit del design se la regola è nello stesso repository.

**Proposta.** Quando un argomento passa a un handoff, le sue regole diventano testo del file di handoff.

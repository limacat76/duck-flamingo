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

No, questo è un po' debole e blocca il design futuro.
Deve essere qualcosa di più incisivo.

| "Niente cache, due terminali mostrerebbero liste diverse" | Perché no: nessuna cache delle attività |

Questa è una buona casistica. Anche se niente cache non dice nulla della funzionalità.

| "Niente database, punto" | Strada scartata, senza motivo |

Sì propone in open-questions.

| "Chiama il comando `done`, è più corto" | Nessuna: il motivo resta nel design |

Esatto.

| "Non adesso, ne riparliamo" | Nessuna: è un handoff |

Esatto.

| "No, stampalo sullo schermo e non su file" | Nessuna: il nuovo requisito dice già tutto |

Esatto.

| "ok" sotto una proposta che ha un perché scritto dall'agente | Nessuna: il motivo non viene dall'utente |

Esatto.

Aggiungi anche gli esempi lo chiede un utente, su un nuovo design oppure su una cosa as-is che non vuole cambiare. Direttive "una tantum" dal feedback non si propongono come regole, le regole sono per l'auto-valutazione dell'agente e per il controllo in merge request.

Riscrivi la lista e falla valutare una tantum da un opus grumpy e scettico, un manager che vuole fatto tutto e subito bene, e allo stesso tempo non vuole che i subordinati facciano dei pasticci. Il papà di mr. "make no mistakes."

**Requisito.** Il riassunto in chat elenca le regole create, cambiate ed eliminate, ognuna in una riga.

**Perché.** L'utente corregge subito una regola capita male, prima che il revisore la usi.

## Il file di una regola

**Requisito.** Una regola ha la stessa forma nel design e dopo il design.

**Requisito.** Una regola può avere un link a una pagina web o a un ticket.

**Requisito.** Ogni regola è un file, nella lingua del design. Il nome del file ha il codice e il contenuto, per esempio `SHOP-2-nessuna-cache-delle-attivita.md`:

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

Fantastico.

**Perché.** Con un file per regola, due persone che lavorano insieme non modificano lo stesso file.

**Requisito.** Il codice è il prefisso del progetto, scelto nel [setup](setup.md#il-comando), con il primo numero libero. Se due branch usano lo stesso numero, l'esito della revisione lo segnala, e la regola arrivata per ultima prende il numero successivo.

Si propone all'utente, se possibile tramite la ui.

**Perché.** Un codice breve si cita in una risposta o in una pull request.

## Chi legge le regole

**Proposta.** Una regola ricorda il motivo di una scelta anche a chi implementa. Alla domanda "Perché l'autenticazione a due fattori non ha una cache con endpoint pubblici?", la risposta è "Viola SARCAVOLO-2".

Le regole si triggherano al fondo dell'implementazione. Si chiede all'agente implementatore di non leggerle troppo presto.

**Requisito.** Il testo di un perché no o di una strada scartata sta solo nella regola. I documenti del design contengono solo ciò che si deve fare.

**Perché.** Una nota su una strada scartata mette quell'idea davanti a chi implementa.

**Requisito.** Con la revisione attiva, la sezione per chi implementa nel `README.md` del design dice: "Se una scelta ti sembra strana o mancante, cerca il motivo nei nomi dei file delle regole", con i percorsi delle [directory](livelli.md#dove-stanno). Chi implementa apre solo il file che risponde alla sua domanda, e nella risposta cita il codice.

**Proposta.** Prima di scrivere una proposta o una domanda, l'agente del design legge i nomi dei file delle regole e lascia fuori le strade già scartate. Apre un file solo per cambiarlo.

Se il design si deve cambiare, arriva qualcuno che vorrebbe fare X ma le regole vanno al contrario, df:design trascrive la richiesta come open question e specifica il **Conflitto.** con la regola che va in conflitto dando se possibile una proposta alternativa. Alché l'utente sceglierà se rimuovere la regola accettare la proposta oppure scartare il requisito.

## Quando una regola cambia

**Proposta.** Un feedback che contraddice una regola la riscrive o la elimina, nello stesso commit del design se la regola è nello stesso repository.

Passiamo a un open question per sicurezza?

**Requisito.** Quando un argomento passa a un handoff, le sue regole diventano testo del file di handoff.

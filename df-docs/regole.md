# Le regole

**Requisito.** Una regola ricorda perché una scelta è stata fatta, o perché no, e le pull request successive vengono controllate con quella regola.

**Requisito.** Le regole sono poche e semplici. Un perché può restare solo nel design, senza diventare una regola.

**Requisito.** Nei progetti con la revisione attiva, `/df:df-design` e `/df:df-feedback` creano le regole dai perché e dai perché no che l'utente indica. Una strada scartata a prescindere diventa una regola solo dopo una domanda in `open-questions.md`.

**Requisito.** Le regole servono all'autovalutazione dell'agente e al controllo nella pull request. Un'indicazione che vale una volta sola resta fuori dalle regole.

**Requisito.** Un argomento che passa a un handoff non crea una regola.

## Che cosa crea una regola

**Requisito.** Un motivo dell'utente diventa una regola se dice chi o che cosa si rompe, e se una pull request successiva può causare quel danno senza accorgersene. Il danno lo indica l'utente. Se l'utente chiede di farne una regola, l'agente la crea.

L'utente può specificare una regola incompleta e l'agente propone cercando di completare al meglio possibile.

**Proposta.** La regola dice che cosa deve restare vero per chi avrebbe il danno, nella funzionalità o in tutto il prodotto. È ampia quanto il motivo, anche quando l'utente lo dice parlando di un solo dettaglio. La tecnica che oggi evita il danno va nella Verifica.

| L'utente dice | Regola | Verifica |
|---|---|---|
| "I nomi dei campi li interpreta il modello, perché anche un ungherese o un indiano devono poter usare la skill" | Chi scrive in una lingua qualsiasi può usare tutte le skill, con i file nella sua lingua e nella sua scrittura | Crea, sospendi ed elenca due regole in ungherese e due in hindi. Negli script, cerca elenchi di parole di alcune lingue |

Rivedi questa parte perché non ci ho capito molto.

**Perché.** Una regola che nomina solo i nomi dei campi lascia passare uno script che confronta i valori, e il danno è lo stesso.

**Proposta.** Una regola si controlla leggendo solo la regola e il codice. La Verifica contiene almeno una prova da eseguire, con un caso che il codice non nomina.

Questi motivi diventano una regola:

| L'utente dice | Tipo | Regola |
|---|---|---|
| "La contabilità importa il CSV ogni lunedì. Se cambiano le colonne, le fatture si fermano" | Perché | Le colonne del CSV sono `text` e `done`, in quest'ordine |

In parte sì. Ma quale CSV andrebbe specificato nella regola finale.

| "Niente cache, con due terminali aperti vedrei due liste diverse" | Perché no | Ogni comando mostra le attività salvate in quel momento, anche quelle aggiunte da un altro terminale |

Anche questo, dov'è il contesto? Vale per tutti i comandi?

| "Lo chiede Gertie, che è daltonica: un ritardo non si deve riconoscere solo dal colore", in un design nuovo | Perché | Dove il programma segnala un ritardo, lo segnala anche senza colori |

Perché solo i ritardi? Non guarda anche il resto?

| "Aggiungi le scadenze, ma `todo.py` senza argomenti resta com'è: Gertie ha uno script che legge quelle righe", su una cosa che esiste già | Perché | `todo.py` senza argomenti stampa una riga per attività: il numero, `x` o uno spazio, il testo |

Questa diventerebbe una buona regola. товарищ
Magari sarebbe da documentare.

Negli altri casi l'agente non crea una regola:

| L'utente dice | Che cosa succede |
|---|---|
| "Niente database, punto" | Una domanda in `open-questions.md` propone la regola "Le attività restano in `tasks.json`" e chiede se c'è un motivo |
| "Esporta in CSV, così apro le attività in un foglio di calcolo" | Il motivo resta nel design: dice a che cosa serve la funzione, e non che cosa si rompe |
| "Chiama il comando `done`, è più corto" | Il motivo resta nel design: è una preferenza |
| "Non adesso, ne riparliamo" | È un handoff |
| "No, stampalo sullo schermo e non su file" | Il nuovo requisito dice già tutto |
| "ok" sotto una proposta, con un perché scritto dall'agente o senza perché | La proposta diventa un requisito. Un motivo dell'agente resta nel design, perché non viene dall'utente |
| "Per questa volta, fai provare l'esportazione anche a un altro agente" | L'agente lo fa una volta |

**Requisito.** Il riassunto in chat elenca le regole create, cambiate ed eliminate, ognuna in una riga.

**Perché.** L'utente corregge subito una regola capita male, prima che il revisore la usi.

## Il file di una regola

**Requisito.** Una regola ha la stessa forma nel design e dopo il design.

**Requisito.** Una regola può avere un link a una pagina web o a un ticket.

**Requisito.** Ogni regola è un file, nella lingua del design. Il nome del file ha il codice e il contenuto, per esempio `SHOP-2-lista-uguale-in-ogni-terminale.md`:

```markdown
> Per chi rivede una pull request, e per chi cerca il perché di una scelta. Non copiare questo testo nel design.

Tipo: perché no
Regola: ogni comando mostra le attività salvate in quel momento, anche quelle aggiunte da un altro terminale.
Motivo: con una cache, due terminali mostrerebbero liste diverse.
Link: https://board.example.com/SHOP-118
Verifica: cerca nel codice uno stato che sopravvive fra due comandi. Aggiungi un'attività da un terminale e controlla che l'altro la mostri.
```

| Campo | Contenuto |
|---|---|
| Tipo | `perché` se il motivo sostiene una scelta, `perché no` se spiega un rifiuto, `strada scartata` se il rifiuto non ha un motivo |
| Regola | Che cosa deve restare vero |
| Motivo | Le ragioni dell'utente. Senza una ragione dell'utente, il campo manca |
| Link | Una pagina web o un ticket con il contesto. Senza un link dell'utente, il campo manca |
| Verifica | Da dove parte il revisore per controllarla. La scrive l'agente |
| Attiva | `no` se la regola è sospesa. Altrimenti il campo manca |

**Requisito.** I nomi e i valori dei campi sono nella lingua della regola, e li [interpreta il modello](script.md#come-sono-fatti).

**Perché.** Con un file per regola, due persone che lavorano insieme non modificano lo stesso file.

**Requisito.** Il codice è il prefisso del progetto, scelto nel [setup delle regole](setup.md#il-setup-delle-regole), con il primo numero libero. Se due branch usano lo stesso numero, l'esito della revisione lo segnala, e la regola arrivata per ultima prende il numero successivo.

**Requisito.** L'agente propone all'utente il prefisso, e il nuovo numero quando due branch usano lo stesso. Se l'harness ha un'interfaccia per le domande, usa quella.

**Perché.** Un codice breve si cita in una risposta o in una pull request.

## Chi legge le regole

**Requisito.** Le regole entrano in gioco alla fine dell'implementazione, con la [revisione](revisione.md). Il `README.md` del design chiede a chi implementa di non leggerle prima.

**Requisito.** Prima della fine, una regola risponde solo a chi cerca il motivo di una scelta precisa. Alla domanda "Perché l'autenticazione a due fattori non ha una cache con endpoint pubblici?", la risposta è "Viola SARCAVOLO-2".

**Requisito.** Il testo di un perché no o di una strada scartata sta solo nella regola. I documenti del design contengono solo ciò che si deve fare.

**Perché.** Una nota su una strada scartata mette quell'idea davanti a chi implementa.

**Requisito.** Con la revisione attiva, la sezione per chi implementa nel `README.md` del design dice: "Non leggere le regole prima della fine dell'implementazione. Se una scelta ti sembra strana o mancante, cerca il motivo nei nomi dei file delle regole", con i percorsi delle [directory](livelli.md#dove-stanno). Chi implementa apre solo il file che risponde alla sua domanda, e nella risposta cita il codice.

**Proposta.** Prima di scrivere una proposta o una domanda, l'agente del design legge i nomi dei file delle regole e lascia fuori dal design le strade già scartate.

Intendi questo?

Apre un file solo se il nome riguarda la richiesta, oppure per cambiarlo.

Forse sarebbe meglio mettere delle keyword. Valutalo.

## Quando una richiesta contraddice una regola

**Requisito.** `/df:df-design` scrive in `open-questions.md` una richiesta che va contro una regola. Sotto la richiesta, il tag **Conflitto** nomina la regola e dice in che cosa si contraddicono. Quando è possibile, segue una proposta alternativa che rispetta la regola:

```markdown
## 1. Una colonna con la priorità nel CSV

L'esportazione ha anche la colonna `priority`, dopo `done`.

**Conflitto.** SHOP-1 dice che le colonne del CSV sono `text` e `done`, perché la contabilità importa il file ogni lunedì.

**Proposta.** La colonna `priority` compare solo con l'opzione `--priority`.
```

**Requisito.** L'utente sceglie fra tre risposte:

| Risposta | Che cosa cambia |
|---|---|
| Rimuovere la regola | La regola è eliminata, e la richiesta diventa un requisito |
| Accettare la proposta alternativa | La proposta diventa un requisito, e la regola resta |
| Scartare la richiesta | La domanda è eliminata, e la regola resta |

**Requisito.** L'utente può anche riscrivere la regola. La richiesta diventa allora un requisito.

**Requisito.** Il nuovo tag entra nella tabella di esempio del tag di `df-mode`: `Conflict` in inglese, `Conflitto` in italiano, `冲突` in cinese, `矛盾` in giapponese.

## Quando una regola cambia

**Requisito.** Anche un feedback che contraddice una regola diventa una domanda con il tag **Conflitto**, come una richiesta nuova.

**Perché.** Chi scrive il feedback può non ricordare la regola, e una regola cambiata in silenzio toglie una protezione.

**Requisito.** L'agente cambia o elimina subito una regola in due casi: l'utente la nomina, come in "elimina SHOP-2", oppure dice che il motivo non c'è più, come in "la contabilità non importa più il CSV". Il cambiamento è nello stesso commit del design, se la regola è nello stesso repository.

**Requisito.** Quando un argomento passa a un handoff, le sue regole diventano testo del file di handoff.

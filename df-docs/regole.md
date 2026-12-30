# Le regole

**Requisito.** Una regola ricorda perché una scelta è stata fatta, o perché no, e le pull request successive vengono controllate con quella regola.

**Requisito.** Le regole sono poche e semplici. Un perché può restare solo nel design, senza diventare una regola.

**Requisito.** Nei progetti con la revisione attiva, `/df:df-design` e `/df:df-feedback` creano le regole dai perché e dai perché no che l'utente indica. Una strada scartata a prescindere diventa una regola solo dopo una domanda in `open-questions.md`.

**Requisito.** Le regole servono all'autovalutazione dell'agente e al controllo nella pull request. Un'indicazione che vale una volta sola resta fuori dalle regole.

**Requisito.** Un argomento che passa a un handoff non crea una regola.

## Che cosa crea una regola

**Requisito.** Un motivo dell'utente diventa una regola se dice chi o che cosa si rompe, e se una pull request successiva può causare quel danno senza accorgersene. Il danno lo indica l'utente. Se l'utente chiede di farne una regola, l'agente la crea.

**Requisito.** Se l'utente chiede una regola durante un design e la revisione non è attiva, il motivo resta nel design con il tag Perché. Il lavoro continua, e il riassunto nomina `/df:df-rules-setup`.

**Requisito.** L'utente può dare una regola incompleta. L'agente la completa al meglio e la propone.

**Requisito.** L'agente completa da solo ciò che il design o il codice dicono già, come il nome di un comando, e il riassunto in chat mostra la regola completa. Se restano più letture possibili, scrive una domanda in `open-questions.md` con la regola completa come proposta. [Senza un design aperto](#senza-un-design-aperto), la domanda resta in chat.

**Requisito.** Una regola nomina il contesto in cui vale: quale file, quale comando, oppure tutto il programma. Si capisce senza leggere il design.

**Requisito.** L'agente propone una regola che vale ovunque il danno può ripetersi, anche quando l'utente parla di un solo punto. Per esempio, l'utente dice che Gertie è daltonica mentre parla dei ritardi. La regola riguarda tutto ciò che il programma segnala con un colore.

**Perché.** Con una regola che parla solo dei ritardi, una priorità mostrata solo in rosso passa la revisione, e Gertie ha di nuovo lo stesso problema.

**Requisito.** L'utente può restringere la regola quando applicarla ovunque chiede di rifare troppo codice. L'agente glielo suggerisce, e l'utente valuta se ne vale la pena.

**Requisito.** Se il codice di oggi contraddice già la regola in altri punti, l'agente li elenca accanto alla regola, con file e riga, e suggerisce la versione più stretta.

**Requisito.** Durante un design, questa scelta è una domanda in `open-questions.md`, con la regola larga, l'elenco dei punti e la versione più stretta. L'agente crea la regola dopo la risposta.

**Perché.** Con l'elenco davanti, l'utente vede quanto lavoro chiede la regola prima di decidere.

**Requisito.** La regola dice quale risultato protegge, e la tecnica che oggi lo ottiene va nella Verifica. "Ogni comando mostra le attività salvate in quel momento" è un risultato. "Il programma rilegge il file a ogni comando" è una tecnica.

Questi motivi diventano una regola:

| L'utente dice | Tipo | Regola |
|---|---|---|
| "La contabilità importa il CSV ogni lunedì. Se cambiano le colonne, le fatture si fermano" | Perché | Il CSV che `todo.py export` scrive ha le colonne `text` e `done`, in quest'ordine |
| "Niente cache, con due terminali aperti vedrei due liste diverse" | Perché no | Ogni comando di `todo.py` che mostra le attività mostra quelle salvate in quel momento, anche quelle aggiunte da un altro terminale |
| "Lo chiede Gertie, che è daltonica: un ritardo non si deve riconoscere solo dal colore", in un design nuovo | Perché | Tutto ciò che `todo.py` segnala con un colore si riconosce anche senza colori |
| "Aggiungi le scadenze, ma `todo.py` senza argomenti resta com'è: Gertie ha uno script che legge quelle righe", su una cosa che esiste già | Perché | `todo.py` senza argomenti stampa una riga per attività: il numero, `x` o uno spazio, il testo |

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

## Regola ed eval

**Requisito.** Una regola è un vincolo sul prodotto, e una eval misura il comportamento di un agente. Una [eval](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) dà un input a un sistema di AI e valuta l'output con un criterio, per misurare se il sistema riesce nel compito.

| | Regola | Eval |
|---|---|---|
| Che cosa contiene | Che cosa deve restare vero, e perché | Un input e un criterio per valutare il risultato |
| Esempio | I testi delle skill sono in inglese | Un utente chiede in hindi una regola nuova, e la skill la scrive in hindi |
| Chi la controlla | Il revisore, sul codice di una pull request | Un controllo automatico o una persona, sul risultato di sessioni vere |
| Quando | A ogni revisione | Quando cambia il comportamento dell'agente |

**Requisito.** Una regola si controlla leggendo solo la regola e il codice. La Verifica è specifica e costa poco: dice quale file leggere, che cosa cercare, o quale comando breve eseguire. Una prova che richiede una sessione di un agente è un caso di eval.

**Perché.** Le regole si ripetono a ogni revisione, e una Verifica ampia diventa costosa.

## Il file di una regola

**Requisito.** Una regola ha la stessa forma nel design e dopo il design.

**Requisito.** Una regola può avere un link a una pagina web o a un ticket.

**Requisito.** Una regola è nella lingua che `Rule-written-in` indica nella [configurazione](setup.md#la-configurazione-della-revisione). Se la riga manca, è nella lingua del design.

**Requisito.** Ogni regola è un file. Il nome del file ha il codice e il contenuto, per esempio `SHOP-2-cache-lista-terminali.md`:

```markdown
> Per chi rivede una pull request, e per chi cerca il perché di una scelta. Non copiare questo testo nel design.

Tipo: perché no
Regola: ogni comando di `todo.py` che mostra le attività mostra quelle salvate in quel momento, anche quelle aggiunte da un altro terminale.
Motivo: con una cache, due terminali mostrerebbero liste diverse.
Link: https://board.example.com/SHOP-118
Verifica: in `todo.py`, controlla che ogni comando rilegga `tasks.json`. Cerca un file o una variabile che conserva la lista fra due comandi.
```

| Campo | Contenuto |
|---|---|
| Tipo | `perché` se il motivo sostiene una scelta, `perché no` se spiega un rifiuto, `strada scartata` se il rifiuto non ha un motivo |
| Regola | Dove vale, e che cosa deve restare vero |
| Motivo | Le ragioni dell'utente. Senza una ragione dell'utente, il campo manca |
| Link | Una pagina web o un ticket con il contesto. Senza un link dell'utente, il campo manca |
| Verifica | Da dove parte il revisore per controllarla. La scrive l'agente |
| Attiva | `no` se la regola è sospesa. Altrimenti il campo manca |

**Requisito.** Il titolo nel nome del file è fatto di parole chiave, quelle che una persona userebbe per cercare la scelta. Se la regola spiega un rifiuto, la prima è la cosa rifiutata, come `cache` nell'esempio.

**Perché.** Chi legge solo i nomi dei file trova la regola con la parola che ha in mente, senza aprire i file.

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

**Requisito.** Prima di scrivere una proposta o una domanda, l'agente del design legge i nomi dei file delle regole e lascia fuori dal design le strade già scartate. Apre un file solo se le sue parole chiave riguardano la richiesta, oppure per cambiarlo.

## Quando una richiesta contraddice una regola

**Requisito.** `/df:df-design` scrive in `open-questions.md` una richiesta che va contro una regola. Sotto la richiesta, il tag **Conflitto** nomina la regola e dice in che cosa si contraddicono. Quando è possibile, segue una proposta alternativa che rispetta la regola:

```markdown
## 1. Una colonna con la priorità nel CSV

L'esportazione ha anche la colonna `priority`, dopo `done`.

**Conflitto.** SHOP-1 dice che il CSV di `todo.py export` ha le colonne `text` e `done`, perché la contabilità importa il file ogni lunedì.

**Proposta.** La colonna `priority` compare solo con l'opzione `--priority`.
```

**Requisito.** L'utente sceglie fra tre risposte:

| Risposta | Che cosa cambia |
|---|---|
| Rimuovere la regola | La regola è eliminata, e la richiesta diventa un requisito |
| Accettare la proposta alternativa | La proposta diventa un requisito, e la regola resta |
| Scartare la richiesta | La domanda è eliminata, e la regola resta |

**Requisito.** L'utente può anche riscrivere la regola. La richiesta diventa allora un requisito.

**Requisito.** Il nuovo tag entra nella tabella di esempio dei tag di `df-mode`: `Conflict` in inglese, `Conflitto` in italiano, `冲突` in cinese, `矛盾` in giapponese.

## Il comando delle regole

**Requisito.** Fuori dal setup, l'utente crea, attiva, disattiva, elimina e sposta le regole con un comando solo, `/df:df-rules`, per esempio `/df:df-rules deactivate SHOP-2`. Senza argomenti, il comando elenca le regole del design aperto e dei due livelli. L'agente lo avvia anche quando l'utente lo chiede in parole sue, come "disattiva SHOP-2 per me".

**Perché.** Le operazioni lavorano sugli stessi file con le stesse domande, e ogni skill in più aggiunge la sua descrizione al contesto di ogni sessione.

### Senza un design aperto

**Requisito.** L'utente può chiedere una o più regole anche quando il progetto non ha un design aperto, per esempio "implementa una regola sulle colonne del CSV e una sui colori". La decisione resta in chat: l'agente completa le regole, fa lì le sue domande, e scrive solo i file delle regole.

**Requisito.** Le regole vanno nel [livello abituale](livelli.md#conservare-le-regole), a meno che l'utente ne indichi un altro.

**Requisito.** Se la revisione non è attiva, l'agente propone il [setup delle regole](setup.md#il-setup-delle-regole) e si ferma, come fa `/df:df-grade`.

**Perché.** Il setup sceglie il prefisso e il livello abituale, che servono per scrivere il file.

## Quando una regola cambia

**Requisito.** Anche un feedback che contraddice una regola diventa una domanda con il tag **Conflitto**, come una richiesta nuova.

**Perché.** Chi scrive il feedback può non ricordare la regola, e una regola cambiata in silenzio toglie una protezione.

**Requisito.** L'agente cambia o elimina subito una regola in due casi: l'utente la nomina, come in "elimina SHOP-2", oppure dice che il motivo non c'è più, come in "la contabilità non importa più il CSV". Il cambiamento è nello stesso commit del design, se la regola è nello stesso repository.

**Requisito.** Quando un argomento passa a un handoff, le sue regole in `df-docs/rules/` diventano testo del file di handoff. Le regole già conservate nei due livelli restano dove sono.

# Il setup

**Requisito.** Un setup prepara il progetto nella home dell'utente.

**Perché.** Senza il setup, l'agente chiede di nuovo la directory a ogni design.

**Requisito.** Un setup attiva, disattiva e personalizza la revisione e le regole del progetto, nei [due livelli](livelli.md).

**Requisito.** Il setup decide quale modello fa da [revisore](revisione.md#il-revisore) nell'harness in cui gira.

**Requisito.** La revisione è opt-in: un progetto la usa solo dopo che il setup l'ha attivata.

**Requisito.** Nel livello condiviso, una persona attiva la revisione e l'attivazione vale per tutti dopo il merge. Ognuno può spegnerla sulla propria macchina.

## Due comandi

**Requisito.** I setup sono due skill separate. Le avvia l'utente, oppure l'agente quando l'utente chiede di configurare Duck Flamingo o le regole:

| Comando | Che cosa prepara |
|---|---|
| `/df:df-setup` | La directory del design |
| `/df:df-rules-setup` | La revisione e le regole |

**Perché.** Chi prepara solo la directory del design non attiva la revisione senza volerlo.

**Requisito.** Ogni comando mostra la configurazione attuale e chiede in un solo messaggio ciò che manca, con una proposta per ogni punto. Poi scrive i file e dice quali ha scritto. Una seconda esecuzione cambia le scelte già fatte.

## La directory del design

**Requisito.** Ogni progetto ha la sua riga in `~/.duck-flamingo/projects.md`, anche quando usa `df-docs/`:

```text
/Users/me/work/shop: df-docs
/Users/me/work/blog: /Users/me/designs/blog
```

**Requisito.** La riga la scrive `/df:df-setup`, oppure `/df:df-design` dopo la risposta dell'utente nel primo design. Dal design successivo, l'agente usa quella directory e chiede solo del worktree.

**Requisito.** Quando `/df:df-design` scrive la riga per la prima volta, il riassunto nomina `/df:df-rules-setup` in una frase, per chi vuole la revisione.

## Un'altra directory al posto della home

**Requisito.** Se la variabile d'ambiente `DUCK_FLAMINGO_HOME` è impostata, le skill e gli script usano quella directory al posto di `~/.duck-flamingo/`. Vale per `projects.md`, per le regole personali e per la configurazione della revisione:

```text
DUCK_FLAMINGO_HOME="$(mktemp -d)" claude
```

**Perché.** Si dice una volta sola, e vale per il setup e per tutti i comandi successivi della sessione. Una prova lascia intatta la configurazione vera.

**Requisito.** Quando una skill dice quale file ha scritto, mostra il percorso vero.

## Il setup delle regole

**Requisito.** La prima domanda è se l'utente lavora da solo o in team. La risposta sceglie la colonna delle proposte:

| Punto | Da solo | In team |
|---|---|---|
| Livello abituale delle regole | Personale | Condiviso |
| Prefisso delle regole | Dal nome del progetto, per esempio `SHOP` | Dal nome del progetto, per esempio `SHOP` |
| Modello del revisore in Claude Code | `sonnet` | `opus` |
| Modello del revisore in Grok Build | Il modello predefinito dell'harness | Il modello predefinito dell'harness |
| Regole per ogni revisore | 10 | 10 |
| Commento automatico sulla pull request | Spento | Spento |

**Perché.** Chi lavora da solo su un piano da 20 dollari condivide i limiti fra lavoro e revisione, e un modello più leggero ne lascia di più al lavoro.

## La configurazione della revisione

**Requisito.** Se il livello abituale è quello condiviso, `.duck-flamingo/review.md` nel repository dice che la revisione è attiva. Nella home restano la directory del design e il modello del revisore.

**Requisito.** Il file del repository contiene ciò che vale per tutto il team:

```text
Review: on
Prefix: SHOP
Rule-written-in: Italian
Comment: off
```

**Requisito.** `Rule-written-in` è la lingua delle [regole](regole.md#il-file-di-una-regola) del progetto.

**Requisito.** Il setup delle regole la chiede insieme agli altri punti. Propone la lingua che il progetto chiede per i suoi documenti, oppure quella della chat se il progetto non ne chiede una.

**Requisito.** Nella home, ogni progetto ha `~/.duck-flamingo/rules/<progetto>/review.md`, accanto alle sue regole personali:

```text
Project: /Users/me/work/shop
Review: on
Rules-per-reviewer: 10
Model-claude-code: opus
Model-grok-build: grok-4.7
```

La chiave in `Project` è la stessa di `projects.md`, e due progetti con lo stesso nome hanno due directory diverse. Se il livello abituale è quello personale, questo file contiene anche le righe che altrimenti stanno nel repository. `Review: off` spegne la revisione su questa macchina, anche quando il repository la attiva.

**Requisito.** Quando il repository attiva la revisione, `Review: off` nella home ferma solo `/df:df-grade` su questa macchina. Le altre skill continuano a creare e rispettare le regole. Il `README.md` del design chiede allora a chi implementa solo quali regole conservare e dove.

**Perché.** Chi spegne la revisione può farlo per risparmiare soldi e tempo, e guardare solo le regole che gli interessano.

## Il modello del revisore

**Requisito.** Al primo `/df:df-grade` in un progetto clonato che ha la revisione attiva, l'agente chiede se continuare e con quale modello.

**Requisito.** La risposta va nel file del progetto nella home, e un "no" lo scrive con `Review: off`.

**Requisito.** Il setup scrive il modello solo per l'harness in cui gira. In un altro harness, il primo `/df:df-grade` chiede il modello e completa il file.

**Requisito.** `/df:df-grade` passa il modello al subagent quando lo avvia. Se l'harness rifiuta quel modello, la revisione usa il modello della sessione, e l'esito lo dice.

**Perché.** Un'organizzazione può limitare i modelli disponibili, e in Grok Build un'impostazione può togliere all'agente la scelta del modello dei subagent.

**Requisito.** L'utente può nominare il modello nel comando, come in `/df:df-grade con opus`. Il modello vale per quella revisione. Se manca ancora la configurazione, l'agente lo salva e comincia senza la [domanda](#la-domanda-della-prima-revisione).

### La domanda della prima revisione

**Requisito.** `SKILL.md` di `df-grade` contiene questa sezione. L'agente traduce il messaggio nella lingua dell'utente:

```markdown
## The first review on this machine

If the repository has the review on, but the home of the user has no settings for this project, send this message and wait for the answer. Start no reviewer before it.

> This project checks each pull request against its rules. The check runs on your machine and counts toward the limits of your plan.
>
> Which model should do it? I suggest `<model>`, because `<reason in a few words>`.
>
> If you prefer not to run these checks on this machine, answer "no". Nothing changes for the rest of the team.

| Answer | What you do |
|---|---|
| A model, or "ok" | Save the model in the settings of the project, and start the review |
| "No" | Save `Review: off` in the same file, and stop. Say that `/df:df-rules-setup` turns the review on again |

End your reply with the path of the file that you wrote.

If the settings exist, but have no model for this harness, ask only which model to use.
```

**Perché.** L'utente capisce che cosa parte, che cosa consuma e per chi vale la risposta, anche se non ha mai configurato Duck Flamingo.

**Requisito.** Il modello suggerito è quello della [colonna "In team"](#il-setup-delle-regole).

**Perché.** La domanda arriva solo quando la revisione è attiva nel repository, cioè nel livello condiviso.

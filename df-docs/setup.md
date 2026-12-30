# Il setup

**Requisito.** Un setup prepara il progetto nella home dell'utente.

**Perché.** Senza il setup, l'agente chiede di nuovo la directory a ogni design.

**Requisito.** Un setup attiva, disattiva e personalizza la revisione e le regole del progetto, nei [due livelli](livelli.md).

**Requisito.** Il setup decide quale modello fa da revisore scettico nell'harness in cui gira.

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

## Il setup delle regole

**Proposta.** La prima domanda è se l'utente lavora da solo o in team. La risposta sceglie la colonna delle proposte:

| Punto | Da solo | In team |
|---|---|---|
| Livello abituale delle regole | Personale | Condiviso |
| Prefisso delle regole | Dal nome del progetto, per esempio `SHOP` | Dal nome del progetto, per esempio `SHOP` |
| Modello del revisore in Claude Code | `sonnet` | `opus` |
| Modello del revisore in Grok Build | Il modello predefinito dell'harness | Il modello predefinito dell'harness |
| Regole per ogni revisore | 10 | 10 |
| Controllo delle regole nuove contro il design di destinazione | Spento | Spento |
| Commento automatico sulla pull request | Spento | Spento |

**Perché.** Chi lavora da solo su un piano da 20 dollari condivide i limiti fra lavoro e revisione, e un modello più leggero ne lascia di più al lavoro.

## La configurazione della revisione

**Requisito.** Se il livello abituale è quello condiviso, `.duck-flamingo/review.md` nel repository dice che la revisione è attiva. Nella home restano la directory del design e il modello del revisore.

**Requisito.** Il file del repository contiene ciò che vale per tutto il team:

```text
Review: on
Prefix: SHOP
Check-new-rules: off
Design: docs/architecture
Comment: off
```

`Design` è la directory che il secondo dei [controlli](revisione.md#ordine-dei-controlli) legge nel branch di destinazione.

**Requisito.** Nella home, ogni progetto ha `~/.duck-flamingo/rules/<progetto>/review.md`, accanto alle sue regole personali:

```text
Project: /Users/me/work/shop
Review: on
Rules-per-reviewer: 10
Model-claude-code: opus
Model-grok-build: grok-4.7
```

La chiave in `Project` è la stessa di `projects.md`, e due progetti con lo stesso nome hanno due directory diverse. Se il livello abituale è quello personale, questo file contiene anche le righe che altrimenti stanno nel repository. `Review: off` spegne la revisione su questa macchina, anche quando il repository la attiva.

## Il modello del revisore

**Requisito.** Al primo `/df:df-grade` in un progetto clonato che ha la revisione attiva, l'agente chiede se continuare e con quale modello.

**Requisito.** La risposta va nel file del progetto nella home, e un "no" lo scrive con `Review: off`.

**Requisito.** Il setup scrive il modello solo per l'harness in cui gira. In un altro harness, il primo `/df:df-grade` chiede il modello e completa il file.

**Requisito.** `/df:df-grade` passa il modello al subagent quando lo avvia. Se l'harness rifiuta quel modello, la revisione usa il modello della sessione, e l'esito lo dice.

**Perché.** Un'organizzazione può limitare i modelli disponibili, e in Grok Build un'impostazione può togliere all'agente la scelta del modello dei subagent.

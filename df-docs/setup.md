# Il setup

**Requisito.** Un setup prepara il progetto nella home dell'utente.

Forse servirebbe un /df:rules-setup per evitare di far entrare qualcuno nell'opt-in

**Perché.** Senza il setup, l'agente chiede di nuovo la directory a ogni design.

**Requisito.** Il setup attiva, disattiva e personalizza le regole di revisione del progetto, nei [due livelli](livelli.md).

**Requisito.** Il setup decide quale modello fa da revisore scettico nell'harness in cui gira.

**Requisito.** La revisione è opt-in: un progetto la usa solo dopo che il setup l'ha attivata.

**Requisito.** Nel livello condiviso, una persona attiva la revisione e l'attivazione vale per tutti dopo il merge. Ognuno può spegnerla sulla propria macchina.

## Il comando

**Proposta.** Il setup è una nuova skill, `/df:df-setup`. La avvia l'utente, oppure l'agente quando l'utente chiede di configurare Duck Flamingo.

**Proposta.** Il comando mostra la configurazione attuale e chiede in un solo messaggio ciò che manca, con una proposta per ogni punto. Poi scrive i file e dice quali ha scritto.

| Punto | Da solo | In team |
|---|---|---|
| Directory del design | `df-docs/` | `df-docs/` |
| Revisione | Attiva | Attiva |
| Livello abituale delle regole | Personale | Condiviso |
| Prefisso delle regole | Dal nome del progetto, per esempio `SHOP` | Dal nome del progetto, per esempio `SHOP` |
| Modello del revisore in Claude Code | `sonnet` | `opus` |
| Modello del revisore in Grok Build | Il modello predefinito dell'harness | Il modello predefinito dell'harness |

**Proposta.** La prima domanda è se l'utente lavora da solo o in team. La risposta sceglie la colonna.

**Perché.** Chi lavora da solo su un piano da 20 dollari condivide i limiti fra lavoro e revisione, e un modello più leggero ne lascia di più al lavoro.

**Proposta.** Un nuovo `/df:df-setup` sullo stesso progetto cambia una scelta già fatta. Elenca anche le regole dei due livelli, e l'utente può sospenderne una, riattivarla, cambiarne il testo, spostarla nell'altro livello o aggiungerne una sua.

## La directory del design

**Proposta.** Ogni progetto ha la sua riga in `~/.duck-flamingo/projects.md`, anche quando usa `df-docs/`:

```text
/Users/me/work/shop: df-docs
/Users/me/work/blog: /Users/me/designs/blog
```

**Proposta.** La riga la scrive il setup, oppure `/df:df-design` dopo la risposta dell'utente nel primo design. Dal design successivo, l'agente usa quella directory e chiede solo del worktree.

**Proposta.** Quando `/df:df-design` scrive la riga per la prima volta, il riassunto nomina `/df:df-setup` in una frase, per chi vuole la revisione.

## La configurazione della revisione

**Requisito.** Se il livello abituale è quello condiviso, `.duck-flamingo/review.md` nel repository dice che la revisione è attiva. Nella home restano la directory del design e il modello del revisore.

**Proposta.** Il file del repository contiene due righe:

```text
Review: on
Prefix: SHOP
```

**Proposta.** `~/.duck-flamingo/review.md` ha una riga per progetto, con la directory delle regole personali e una colonna per harness:

```markdown
| Project | Review | Prefix | Rules | claude-code | grok-build |
|---|---|---|---|---|---|
| /Users/me/work/shop | on | SHOP | shop | opus | grok-4.7 |
| /Users/me/work/blog | on | BLOG | blog | sonnet | |
```

La chiave del progetto è la stessa di `projects.md`. `Rules` è una directory dentro `~/.duck-flamingo/rules/`, e due progetti con lo stesso nome ne hanno due diverse. `Review` a `off` spegne la revisione su questa macchina, anche quando il repository la attiva.

## Il modello del revisore

**Requisito.** Al primo `/df:df-grade` in un progetto clonato che ha la revisione attiva, l'agente chiede se continuare e con quale modello.

**Proposta.** La risposta diventa la riga del progetto nella home, e un "no" la scrive con `Review` a `off`.

**Proposta.** Il setup scrive il modello solo nella colonna dell'harness in cui gira. In un altro harness, il primo `/df:df-grade` chiede il modello e completa la riga.

**Proposta.** `/df:df-grade` passa il modello al subagent quando lo avvia. Se l'harness rifiuta quel modello, la revisione usa il modello della sessione, e l'esito lo dice.

**Perché.** Un'organizzazione può limitare i modelli disponibili, e in Grok Build un'impostazione può togliere all'agente la scelta del modello dei subagent.

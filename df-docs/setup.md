# Il setup

**Requisito.** Un setup prepara il progetto nella home dell'utente.

**Perché.** Senza il setup, l'agente chiede di nuovo la directory a ogni design.

**Requisito.** Il setup attiva, disattiva e personalizza le regole di revisione del progetto. Le regole stanno nel progetto o in una directory dell'utente.

**Requisito.** Il setup decide quale modello fa da revisore scettico nell'harness in cui gira.

**Requisito.** La revisione è opt-in: un progetto la usa solo dopo che il setup l'ha attivata.

## Il comando

**Proposta.** Il setup è una nuova skill, `/df:df-setup`. La avvia l'utente, oppure l'agente quando l'utente chiede di configurare Duck Flamingo.

**Proposta.** Il comando mostra la configurazione attuale e chiede in un solo messaggio ciò che manca, con una proposta per ogni punto. Poi scrive i file e dice quali ha scritto.

| Punto | Da solo | In team |
|---|---|---|
| Directory del design | `df-docs/` | `df-docs/` |
| Revisione | Attiva | Attiva |
| Modello del revisore in Claude Code | `sonnet` | `opus` |
| Modello del revisore in Grok Build | Il modello predefinito dell'harness | Il modello predefinito dell'harness |

**Proposta.** La prima domanda è se l'utente lavora da solo o in team. La risposta sceglie la colonna.

**Perché.** Chi lavora da solo su un piano da 20 dollari condivide i limiti fra lavoro e revisione, e un modello più leggero ne lascia di più al lavoro.

**Proposta.** Un nuovo `/df:df-setup` sullo stesso progetto cambia una scelta già fatta. Elenca anche le regole, e l'utente può sospenderne una, riattivarla, cambiarne il testo o aggiungerne una sua.

## La directory del design

**Proposta.** Ogni progetto ha la sua riga in `~/.duck-flamingo/projects.md`, anche quando usa `df-docs/`:

```text
/Users/me/work/shop: df-docs
/Users/me/work/blog: /Users/me/designs/blog
```

**Proposta.** La riga la scrive il setup, oppure `/df:df-design` dopo la risposta dell'utente nel primo design. Dal design successivo, l'agente usa quella directory e chiede solo del worktree.

**Proposta.** Quando `/df:df-design` scrive la riga per la prima volta, il riassunto nomina `/df:df-setup` in una frase, per chi vuole la revisione.

## La configurazione della revisione

**Proposta.** `~/.duck-flamingo/review.md` ha una riga per progetto e una colonna per harness:

```markdown
| Project | Review | claude-code | grok-build |
|---|---|---|---|
| /Users/me/work/shop | on | opus | grok-4.7 |
| /Users/me/work/blog | on | sonnet | |
```

Con la revisione spenta, il valore di `Review` è `off`. La chiave del progetto è la stessa di `projects.md`.

## Il modello del revisore

**Proposta.** Il setup scrive il modello solo nella colonna dell'harness in cui gira. In un altro harness, il primo `/df:df-grade` chiede il modello e completa la riga.

**Proposta.** `/df:df-grade` passa il modello al subagent quando lo avvia. Se l'harness rifiuta quel modello, la revisione usa il modello della sessione, e l'esito lo dice.

**Perché.** Un'organizzazione può limitare i modelli disponibili, e in Grok Build un'impostazione può togliere all'agente la scelta del modello dei subagent.

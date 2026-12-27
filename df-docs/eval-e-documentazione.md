# Eval, documentazione e versione

## Eval

**Requisito.** Due casi di `evals/cases/df-design.py` ricevono un controllo in più, senza casi nuovi:

| Caso | Situazione | Che cosa controlla |
|---|---|---|
| `design-open-expansion` | Il design è in un worktree, sul branch `design/due-dates` | `df-docs/README.md` ha la riga `Design branch` con `design/due-dates`, e il testo sul worktree |
| `design-csv-export` | Il design è su `main`, senza worktree | `df-docs/README.md` non ha la riga `Design branch` né il testo sul worktree |

**Perché.** I due casi creano già le due situazioni. Cambia solo `df-design`, quindi un round ha tre casi e, secondo `docs/architecture/EVALS.md`, costa circa $1,30.

Questi controlli guardano il testo del `README.md`, non un'implementazione che lo segue.

## Documentazione

**Requisito.** `docs/usage.md` cambia in due sezioni:

| Sezione | Che cosa dice |
|---|---|
| "The worktree" | Il design e la sua pull request restano sul branch del design. Chi implementa può lavorare in un altro worktree locale |
| "Start the implementation" | L'agente può creare un worktree con un branch locale. Alla fine porta il codice sul branch del design, rimuove `df-docs/`, apre la pull request da lì e dà i comandi per rimuovere il worktree |

**Perché.** Chi legge la guida deve aspettarsi un secondo worktree e una pull request aperta dall'agente.

## Versione

**Requisito.** La versione del plugin diventa 0.4.4 in `.claude-plugin/plugin.json` e `.grok-plugin/plugin.json`.

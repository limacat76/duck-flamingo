# Eval, documentazione e versione

## Eval

**Requisito.** Due casi di `evals/cases/df-design.py` ricevono un controllo in più:

| Caso | Situazione | Che cosa controlla |
|---|---|---|
| `design-open-expansion` | Il design è in un worktree, sul branch `design/due-dates` | `df-docs/README.md` ha [la riga sul worktree](worktree-di-chi-implementa.md#la-riga), con `design/due-dates` |
| `design-csv-export` | Il design è su `main`, senza worktree | `df-docs/README.md` non ha la riga sul worktree |

**Perché.** I due casi creano già le due situazioni.

**Requisito.** Anche il caso `dive-named` di `evals/cases/df-dive.py` riceve un controllo in più: la [riga `Branch`](dive.md) della dive nomina `/df:df-float`.

**Requisito.** Il caso `mode-delete-command` di `evals/cases/df-mode.py` controlla la [regola sul contenuto](contenuto-del-design.md). Nel primo messaggio l'utente chiede anche un comando `undo`, nel secondo lo ritira, e il design contiene solo il comando che cancella.

**Perché.** Cambiano tre skill: `df-design`, `df-dive` e `df-mode`. Un round completo ha nove casi e, secondo `docs/architecture/EVALS.md`, costa circa $3,90 dei $5 del branch.

## Documentazione

**Requisito.** `docs/usage.md` cambia in due sezioni:

| Sezione | Che cosa dice |
|---|---|
| "The worktree" | Il design e la sua pull request restano sul branch del design. Chi implementa può lavorare in un altro worktree locale |
| "Start the implementation" | L'agente può creare un worktree con un branch locale. Il codice torna sul branch del design, e la pull request si apre da lì, dopo che `df-docs/` è stata rimossa |

**Perché.** Chi legge la guida deve aspettarsi un secondo worktree e una pull request che parte dal branch del design.

## Versione

**Requisito.** La versione del plugin diventa 0.4.4 in `.claude-plugin/plugin.json` e `.grok-plugin/plugin.json`.

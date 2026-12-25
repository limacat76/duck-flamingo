# Domande aperte

## In quale file stanno le regole comuni?

Il braindump e l'espansione leggono `df-mode` solo alla chiusura, e i comandi del ciclo non leggono mai le regole comuni. Le possibilità sono una skill a parte, `skills/df-dialogue-mode/SKILL.md`, oppure un file di supporto, `skills/df-mode/dialogue.md`.

**Requisito.** Una skill a parte, con `user-invocable: false` nel frontmatter. Ogni gruppo di comandi ha così il suo mode: `df-dialogue-mode` per le chat libere e `df-mode` per il ciclo di design. Il campo toglie la skill dai comandi sia in Claude Code sia in Grok Build, e le altre skill la leggono lo stesso con un link relativo. `worktree.md` resta in `skills/df-mode/`, e `df-dialogue-mode` lo linka.

Ok.

## Che cosa toglie la cancellazione di un punto che l'utente aveva accettato?

Un punto accettato può comparire anche in altri messaggi dell'utente, che per il resto `expand.md` conserva senza correzioni.

**Requisito.** Vale il criterio di `## Content` in `skills/df-mode/SKILL.md`: dopo la cancellazione, `expand.md` si legge come se il punto non ci fosse mai stato. L'agente toglie il suggerimento, il motivo, la fonte, la risposta e le frasi di altri messaggi che parlano solo di quel punto. Non scrive che il punto c'era. Le altre frasi restano come sono.

Sì, certo, accettiamo la duplicazione del testo ma con uno unit test ci assicuriamo che le sezioni siano uguali, oppure ci assicuriamo con degli agenti che la regola di non duplicazione in un altro file sia seguita.
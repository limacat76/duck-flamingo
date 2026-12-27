# Domande aperte

## Quali parti ha il `README.md` di un design?

L'elenco nella sezione "README" di `skills/df-design/SKILL.md` ha oggi anche una sezione per chi implementa, che dice come comportarsi quando il design non specifica qualcosa. La scelta è se l'elenco la tiene o se la riga sul worktree prende il suo posto.

**Proposta.** L'elenco ha queste parti:

- il promemoria su `df-docs/`
- [la riga sul worktree](worktree-di-chi-implementa.md#la-riga)
- una o due frasi su che cos'è il prodotto o la modifica
- i link agli altri file, in ordine di lettura
- il link alla directory degli handoff, se c'è

`AGENTS.md` ed `evals/project.py` seguono lo stesso elenco. In `AGENTS.md` la frase sugli eval va nel `README.md` del design: "For eval sessions, follow `docs/architecture/EVALS.md`, which says when to stop and ask."

**Perché.** Come trattare ciò che il design non specifica lo decidono l'utente e le sue skill.

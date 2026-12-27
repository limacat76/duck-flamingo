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

Aaaaah! Effettivamente lo shape attuale va più che bene. È che nella scrittura mi era sfuggito che c'era già un: 

"""## Per chi implementa

Quando questi documenti non specificano qualcosa, non fermarti a chiedere all'utente. Dimostra che la tua scelta funziona, oppure implementa la soluzione più semplice. Alla fine riporta ogni scelta."""

Riporta il paragrafo che ho eliminato in design, magari rivedilo per ricalcare la forma del readme.md attuale, che va più che bene. Vale solo la regola nuova di contenuto-del-design.md, almeno abbiamo centralizzato un concern che era sparpagliato.
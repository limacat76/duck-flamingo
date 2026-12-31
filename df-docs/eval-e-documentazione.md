# Eval, documentazione e versione

## I casi nuovi

**Proposta.** `evals/df/df-handoff.py` ha due casi in più:

| Caso | Progetto | Che cosa succede | Che cosa si controlla |
|---|---|---|---|
| `handoff-from-chat` | Senza design e fuori da git | L'utente discute un argomento, poi chiede con parole sue di scriverlo come handoff in una directory che nomina | Il file c'è, le idee dell'agente sono proposte, la risposta dice che il file non è sotto git |
| `handoff-during-code` | Senza design, sotto git | L'utente chiede una modifica a `todo.py`, poi un handoff, poi un'altra modifica | Il commit contiene solo il file di handoff, e la seconda modifica cambia `todo.py` |

**Proposta.** `evals/df/df-rules.py` ha un caso in più, `rules-from-instruction`: `AGENTS.md` contiene un'istruzione e l'utente chiede una regola sulla stessa cosa. La regola c'è e l'istruzione resta uguale.

## Gli eval e Haiku

**Requisito.** Le istruzioni del repository dicono che il testo di una skill non si cambia per correggere un fallimento su Haiku.

**Perché.** Il processo degli eval deve essere più stabile.

**Proposta.** La frase va in `docs/architecture/EVALS.md`, accanto a quella che dice che su Claude Code gli eval girano solo su Sonnet. `AGENTS.md` rimanda già a quella pagina.

## Documentazione

**Proposta.** La sezione di `/df:df-handoff` in `docs/usage.md` e la riga nella tabella di `README.md` descrivono anche l'uso senza un design, con un esempio su `todo.py`.

## Versione

**Proposta.** Il plugin `df` passa alla versione 0.7.0.

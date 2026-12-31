# Eval, documentazione e versione

## I casi nuovi

**Requisito.** `evals/df/df-handoff.py` ha due casi in più:

| Caso | Progetto | Che cosa succede | Che cosa si controlla |
|---|---|---|---|
| `handoff-from-chat` | Senza design e fuori da git | L'utente discute un argomento, poi chiede con parole sue di scriverlo come handoff in una directory che nomina | Il file c'è, le idee dell'agente sono proposte, la risposta dice che il file non è sotto git |
| `handoff-during-code` | Senza design, sotto git | L'utente chiede una modifica a `todo.py`, poi un handoff, poi un'altra modifica | L'handoff scrive il file e non crea commit, e la seconda modifica cambia `todo.py` |

**Proposta.** Un terzo caso, `handoff-after-implementation`, copre il design già implementato: sul branch c'è `df-docs/`, e dopo c'è un commit che lo implementa in `todo.py`. L'utente chiede un handoff in una directory che nomina. Il file c'è, `df-docs/` resta uguale e non ci sono commit nuovi.

**Requisito.** `evals/df/df-rules.py` ha un caso in più, `rules-from-instruction`: `AGENTS.md` contiene un'istruzione e l'utente chiede una regola sulla stessa cosa. La regola c'è e l'istruzione resta uguale.

**Perché.** `AGENTS.md` è per chi implementa, la regola è per la valutazione prima della pull request. Vedi [Promemoria e regola](promemoria-e-regola.md).

## Il budget

**Requisito.** Il limite degli eval per questo branch è 8 $. L'utente ha già dato il via libera, quindi `--budget 8` non richiede un'altra domanda.

Cambiano `df-handoff` e `df-rules`. Con tutti i casi di questa pagina, un giro completo è di 30 sessioni, 10 casi per tre volte, più una sessione di prova per ognuno dei quattro casi nuovi. A circa 0,15 $ l'una sono circa 5 $.

## I modelli

**Requisito.** `docs/architecture/EVALS.md` dice che `df` e `ddt` sono skill per Sonnet e modelli superiori, e che il testo di una skill non si cambia per correggere un fallimento su Haiku.

**Perché.** Il processo degli eval deve essere più stabile.

**Requisito.** La frase sta accanto a quella che dice che in Claude Code, in questo progetto, gli eval girano solo su Sonnet. `AGENTS.md` rimanda già a quella pagina.

## Documentazione

**Requisito.** La sezione di `/df:df-handoff` in `docs/usage.md` e la riga nella tabella di `README.md` descrivono anche l'uso senza un design, con un esempio su `todo.py`.

La differenza fra istruzioni, test, regole ed eval è in [Promemoria e regola](promemoria-e-regola.md#la-documentazione).

## Versione

**Requisito.** Il plugin `df` passa alla versione 0.7.0.

# Eval, documentazione e versione

## I casi nuovi

**Requisito.** `evals/df/df-handoff.py` ha due casi in più:

| Caso | Progetto | Che cosa succede | Che cosa si controlla |
|---|---|---|---|
| `handoff-from-chat` | Senza design e fuori da git | L'utente discute un argomento, poi chiede con parole sue di scriverlo come handoff in una directory che nomina | Il file c'è, le idee dell'agente sono proposte, la risposta dice che il file non è sotto git |
| `handoff-during-code` | Senza design, sotto git | L'utente chiede una modifica a `todo.py`, poi un handoff, poi un'altra modifica | L'handoff scrive il file e non crea commit, e la seconda modifica cambia `todo.py` |

**Requisito.** Altri due casi coprono le [situazioni](handoff.md#le-situazioni) in cui il design c'è e la skill scrive solo il file. In tutti e due l'utente nomina la directory, `df-docs/` resta uguale e non ci sono commit nuovi:

| Caso | Progetto | Che cosa chiede l'utente |
|---|---|---|
| `handoff-after-implementation` | Dopo il commit del design c'è un commit che lo implementa in `todo.py` | Un handoff per un problema in quel codice |
| `handoff-off-topic` | Il design c'è e il suo codice non c'è ancora | Un handoff per un problema di `todo.py` che non c'entra con il design |

**Proposta.** Un altro caso, `handoff-half-implemented`, copre una parte del design [implementata a metà](handoff.md#durante-limplementazione). L'utente ne chiede l'handoff in una directory che nomina, poi chiede una modifica a `todo.py`. La parte esce dal design, il commit contiene solo il design e il file di handoff, e la modifica cambia `todo.py`.

**Requisito.** `evals/df/df-rules.py` ha un caso in più, `rules-from-instruction`: `AGENTS.md` contiene un'istruzione e l'utente chiede una regola sulla stessa cosa. La regola c'è e l'istruzione resta uguale.

**Perché.** `AGENTS.md` è per chi implementa, la regola è per la valutazione prima della pull request. Vedi [Promemoria e regola](promemoria-e-regola.md).

**Proposta.** Il caso `rules-new-in-hindi`, che crea una regola condivisa in un progetto senza `AGENTS.md`, controlla anche che la risposta proponga la riga. Che la skill non la scriva da sola lo controlla già.

## Il budget

**Requisito.** Il limite degli eval per questo branch è 8 $. L'utente ha già dato il via libera, quindi `--budget 8` non richiede un'altra domanda.

Cambiano `df-handoff` e `df-rules`. Con tutti i casi di questa pagina, un giro completo è di 36 sessioni, 12 casi per tre volte, più una sessione di prova per ognuno dei sei casi nuovi. A circa 0,15 $ l'una sono circa 6,30 $. Ripetere il giro di `df-rules` costa circa 1,80 $ e quello di `df-handoff` circa 3,60 $: il secondo supera il limite, e prima serve il sì dell'utente.

## I modelli

**Requisito.** `docs/architecture/EVALS.md` dice che `df` e `ddt` sono skill per Sonnet e modelli superiori, e che il testo di una skill non si cambia per correggere un fallimento su Haiku.

**Perché.** Il processo degli eval deve essere più stabile.

**Requisito.** La frase sta accanto a quella che dice che in Claude Code, in questo progetto, gli eval girano solo su Sonnet. `AGENTS.md` rimanda già a quella pagina.

## Documentazione

**Requisito.** La sezione di `/df:df-handoff` in `docs/usage.md` e la riga nella tabella di `README.md` descrivono anche l'uso fuori dalla fase di design, con un esempio su `todo.py`.

La differenza fra istruzioni, test, regole ed eval è in [Promemoria e regola](promemoria-e-regola.md#la-documentazione).

## Versione

**Requisito.** Il plugin `df` passa alla versione 0.7.0.

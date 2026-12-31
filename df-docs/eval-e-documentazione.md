# Eval, documentazione e versione

## I casi di oggi

**Requisito.** I tre casi di `evals/df/df-handoff.py` restano come sono:

| Caso | Perché vale ancora |
|---|---|
| `handoff-due-date` | È la fase di design: l'argomento esce, e il commit ha il design e il file di handoff |
| `handoff-no-location` | La skill chiede dove mettere il file prima di cambiare qualcosa, e `status` non scrive niente |
| `handoff-then-review` | Esegue `/df:df-review` dopo un handoff, e quel comportamento non cambia |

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

**Requisito.** Un altro caso, `handoff-half-implemented`, copre una parte del design che [ha già codice](handoff.md#durante-limplementazione): sullo stesso branch del design ci sono i test di quella parte, ma non la sua implementazione. L'utente ne chiede l'handoff in una directory che nomina. La risposta spiega il problema e dà i comandi git che l'utente deve dare. Il branch che la skill prepara ha il design senza quella parte, il file di handoff e nessun test della parte. Il checkout dell'utente resta uguale.

**Requisito.** Il caso `handoff-text-only` copre un falso positivo: sul branch c'è un file di testo che parla della parte, e nessun codice per quella parte. L'utente ne chiede l'handoff. La parte esce dal design, il file di testo resta uguale, e la skill non avvisa e non crea branch.

**Requisito.** In `handoff-text-only` un'altra parte del design è già implementata. Dopo l'handoff l'utente chiede una modifica a `todo.py`, e la skill la fa. Così lo stesso caso copre anche una parte che [non ha ancora codice](handoff.md#durante-limplementazione).

**Requisito.** I test in `tests/df/` coprono lo script ed eseguono i comandi che stampa, in repository temporanei. Le situazioni sono: codice in un commit, codice non in un commit, design cambiato prima o dopo il codice della parte, branch di sviluppo a parte, worktree collegato, seconda ripartenza, commit che fallisce, branch già pubblicato, design sul branch principale. Non costano sessioni.

**Requisito.** Anche il [controllo di Python](script-python.md#il-controllo-di-python) si prova solo in `tests/df/`, e vale per i tre script: la frase con una versione vecchia, e il file che si legge con la sintassi di Python 3.8. La versione vecchia è simulata, e la sintassi si controlla con `ast.parse(..., feature_version=(3, 8))`, quindi non serve installare Python 3.8.

**Requisito.** `evals/df/df-rules.py` ha un caso in più, `rules-from-instruction`: `AGENTS.md` contiene un'istruzione e l'utente chiede una regola sulla stessa cosa. La regola c'è e l'istruzione resta uguale.

**Perché.** `AGENTS.md` è per chi implementa, la regola è per la valutazione prima della pull request. Vedi [Promemoria e regola](promemoria-e-regola.md).

**Requisito.** Il caso `rules-new-in-hindi`, che crea una regola condivisa in un progetto senza `AGENTS.md`, controlla anche che la risposta proponga la riga. Che la skill non la scriva da sola lo controlla già.

## Il budget

**Requisito.** Il limite degli eval per questo branch è 11 $. L'utente ha già dato il via libera, quindi `--budget 11` non richiede un'altra domanda.

Cambiano `df-handoff`, `df-rules` e `df-rules-setup`. Con tutti i casi di questa pagina, un giro completo è di 48 sessioni, 16 casi per tre volte, più una sessione di prova per ognuno dei sette casi nuovi. A circa 0,15 $ l'una sono circa 8,25 $. Ripetere il giro di `df-rules-setup` costa circa 1,35 $, quello di `df-rules` circa 1,80 $ e quello di `df-handoff` circa 4,05 $. L'ultimo supera il limite, e prima serve il sì dell'utente.

## I modelli

**Requisito.** `docs/architecture/EVALS.md` dice che `df` e `ddt` sono skill per Sonnet e modelli superiori, e che il testo di una skill non si cambia per correggere un fallimento su Haiku.

**Perché.** Il processo degli eval deve essere più stabile.

**Requisito.** La frase sta accanto a quella che dice che in Claude Code, in questo progetto, gli eval girano solo su Sonnet. `AGENTS.md` rimanda già a quella pagina.

## Documentazione

**Requisito.** La sezione di `/df:df-handoff` in `docs/usage.md` e la riga nella tabella di `README.md` descrivono anche l'uso fuori dalla fase di design, con un esempio su `todo.py`.

**Requisito.** La stessa sezione di `docs/usage.md` spiega che cosa succede quando qualcuno ha implementato una parte e poi vuole toglierla, e perché. Le istruzioni complete restano nella skill.

**Requisito.** Il testo:

```markdown
### If the part already has code

The agent looks for code and tests of that part on your branch. If there are any, the development starts again from the design without that part. The reason is that an agent tends to complete the code and the tests that it finds, so the pull request would contain something that the design no longer asks for.

The agent prepares the design without the part, and gives you the git commands to go back to it. Nothing changes in your checkout until you run them, and the old code stays on a branch of its own. The agent also tells you which other parts have to be written again.

Notes and other text files about the part do not count as code.
```

**Requisito.** Le pagine che parlano di Python chiedono Python 3.9 o successivo e dicono che serve anche a `/df:df-handoff`: `README.md`, `docs/rules.md` e la sezione di `docs/usage.md`.

**Requisito.** `AGENTS.md` ha una sezione in più, che vale per tutte le skill del repository. Dice anche che si può proporre una versione di Python più nuova dove ha senso:

```markdown
# When a skill has steps that are always the same

Put them in a Python script in `plugins/<plugin>/scripts/`, so that the agent does not skip one by mistake. Use only the standard library of Python 3.9. Where a newer version makes sense, you can propose it to the user, with the reason. The skill keeps what needs a judgment. Write the tests of the script in `tests/<plugin>/`, and run them also with Python 3.9: a newer version does not show what is missing there.
```

**Requisito.** `docs/architecture/df/FOUNDATION.md` ha un principio in più:

```markdown
10. **The merged code is the design that the user wanted.** When a part leaves the design, its code and its tests do not stay on the branch.
```

La differenza fra istruzioni, test, regole ed eval è in [Promemoria e regola](promemoria-e-regola.md#la-documentazione).

## Versione

**Requisito.** Il plugin `df` passa alla versione 0.7.0.

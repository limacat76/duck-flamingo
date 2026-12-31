# Chiarimento su Python

Feedback su [Lo script Python](script-python.md). Dopo averlo applicato al design, cancella questo file.

## In breve

- Il requisito resta **Python 3.10 o successivo, solo libreria standard**. Il 3.9 di Apple non è la versione di riferimento del progetto.
- Se `python3` è troppo vecchio, prima di fermarsi la skill prova con `uv`, quando c'è.
- Non servono né `pip` né un venv.

## Perché una sessione può vedere il 3.9

Su questo Mac ci sono più versioni di Python, e `python3` dipende dal `PATH` della shell:

| Shell | `python3` | Versione |
|---|---|---|
| `zsh`, anche di login o interattiva | `/opt/homebrew/bin/python3` | 3.14.6 |
| `bash -lc` | `/usr/bin/python3`, di Apple | 3.9.6 |
| `PATH` minimo, `/usr/bin:/bin:/usr/sbin:/sbin` | `/usr/bin/python3`, di Apple | 3.9.6 |

C'è anche un Python 3.10.20 installato da `uv`. Quindi "`python3` è il 3.9" descrive la shell di quella sessione, non quello che è installato sulla macchina.

Per sapere quale caso è il tuo:

```sh
echo "$PATH"; which -a python3 uv; python3 --version
```

## Perché non un venv o `pip`

- Un venv usa la versione di Python che lo crea. Provato: un venv creato con `/usr/bin/python3` resta 3.9.6.
- `pip` installa pacchetti, non una versione nuova di Python.
- Gli script usano solo la libreria standard, quindi non c'è niente da installare in un venv.

`uv` invece sa trovare un Python adatto anche quando `python3` è vecchio. Provato in `bash -lc`, dove `python3` è il 3.9.6: questo comando esegue `rules.py` con il 3.10.20.

```sh
uv run --no-project --no-python-downloads --python '>=3.10' <plugin>/scripts/rules.py --help
```

- `--no-project` evita che `uv` usi il progetto dell'utente o ci crei un `.venv`.
- `--no-python-downloads` evita di scaricare Python senza chiederlo. Se non c'è una versione adatta, `uv` esce con un errore.

## Che cosa cambia nel design

**Requisito.** Il controllo della versione in `python_version.py` resta com'è.

**Proposta.** La riga comune di `df-rules/rule.md` e `df-handoff/SKILL.md` diventa:

```markdown
If `python3` is missing or the script says that it is too old, run the same command with `uv run --no-project --no-python-downloads --python '>=3.10'` in place of `python3`, and do the same for the other scripts of Duck Flamingo in this chat. If `uv` is missing or finds no Python, tell the user that Duck Flamingo needs Python 3.10 or later, change nothing, and stop.
```

**Proposta.** `uv` è un aiuto e non un requisito: chi ha già `python3` 3.10 o successivo non ne ha bisogno. `README.md` e `docs/rules.md` continuano a chiedere solo Python 3.10.

## Limiti

- Con il `PATH` minimo non si trova nemmeno `uv`, che sta in `/opt/homebrew/bin`. In quel caso la skill si ferma con la frase, e l'utente sistema il `PATH`.
- Oggi `tests.df.test_rules` e `tests.df.test_grade` passano sia con il 3.9.6 sia con il 3.14.6. Il minimo 3.10 è quindi una scelta del progetto, e il codice di adesso non la impone. Abbassarlo a 3.9 sarebbe possibile, ma è una decisione dell'utente e questo file non la propone.

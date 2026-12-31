# Lo script Python

Posso chiederti un favore? Potresti vedere dai jsonl come good-morning fa l'avvio di python? Se non sbaglio era lì che la 3.10 si era resa necessaria per via di una dipendenza (zip?) e credo si sarebbe già lamentato per le eval delle skill. Se la 3.10 non è necessaria possiamo anche passare alla 3.9 qui.

**Requisito.** Duck Flamingo usa Python 3.10 o successivo, solo con la libreria standard. I passi che si possono scrivere in uno script Python stanno lì, e alla skill resta quello che richiede un giudizio.

## `handoff.py`

**Requisito.** Lo script di `/df:df-handoff` è `plugins/df/scripts/handoff.py`, e serve a tutti gli handoff:

| Comando | Quando | Che cosa fa |
|---|---|---|
| `status` | All'inizio di ogni handoff | Stampa i fatti che servono per riconoscere la [situazione](handoff.md#le-situazioni), senza deciderla |
| `prepare` | Quando la parte ha già codice | Riceve i commit con il codice della parte, se ci sono. Il primo dà il punto di partenza, e sul branch principale si annullano tutti. Dice quale dei [due casi](ripartire-dal-design.md#i-due-casi) vale e stampa la directory dove la skill ripulisce il design. Se servono, crea prima il branch e il worktree temporanei, con il design di adesso |
| `commands` | Dopo il commit del design ripulito | Toglie il worktree temporaneo e stampa i comandi per l'utente, secondo il caso e lo stato del checkout |

Fra `prepare` e `commands`, la skill toglie la parte dal design, scrive il file di handoff e fa il commit.

**Requisito.** `status` stampa questi fatti:

- La directory del design, e se il design c'è.
- Il branch di adesso, quello del design e quello principale.
- I commit di codice dopo l'ultimo commit del design, e i file non ancora in un commit.
- Se la directory del design e quella degli handoff sono sotto git.

La skill decide se l'argomento fa parte del design, e se il codice lo implementa.

## Il controllo di Python

**Requisito.** Se non trova Python 3.10 o successivo, `/df:df-handoff` lo dice, non cambia niente e si ferma, come `/df:df-rules-setup`.

**Requisito.** Il controllo è scritto una volta sola, in un punto comune alle regole e a `/df:df-handoff`.

**Requisito.** Il punto comune è un modulo, `plugins/df/scripts/python_version.py`. `rules.py`, `grade.py` e `handoff.py` lo importano prima di tutto il resto. Con una versione vecchia, lo script stampa una frase e si ferma prima di fare qualsiasi cosa:

```text
Duck Flamingo needs Python 3.10 or later, and this is 3.9.
```

**Perché.** La skill non deve eseguire un comando in più. Il messaggio arriva anche a chi usa `/df:df-rules` o `/df:df-grade` su una macchina dove non ha mai eseguito il setup.

**Proposta.** Il file di ogni script si deve poter leggere anche con Python 3.9, altrimenti l'errore di sintassi arriva prima della frase. Per esempio, uno script che usa `match` tiene quel codice in un altro modulo.

### Quando `python3` manca o è vecchio

**Proposta.** La skill prova lo stesso comando con `uv`, e si ferma solo se non funziona nemmeno quello. `df-rules/rule.md` e `df-handoff/SKILL.md` hanno la stessa riga, e `tests/df/test_shared_sections.py` controlla che resti uguale:

```markdown
If `python3` is missing or the script says that it is too old, run the same command with `uv run --no-project --no-python-downloads --python '>=3.10'` in place of `python3`, and do the same for the other scripts of Duck Flamingo in this chat. If `uv` is missing or finds no Python, tell the user that Duck Flamingo needs Python 3.10 or later, change nothing, and stop.
```

**Perché.** `python3` dipende dal `PATH` della shell. Su un Mac può essere il 3.9 di Apple anche quando c'è una versione più nuova, e `uv` sa trovarla.

| Opzione | A che cosa serve |
|---|---|
| `--no-project` | `uv` ignora il progetto dell'utente e non ci crea un `.venv` |
| `--no-python-downloads` | `uv` usa solo le versioni di Python già installate. Se nessuna va bene, esce con un errore |

**Proposta.** `/df:df-rules-setup` legge già `rule.md`, quindi il suo passo con `python3 --version` non serve più.

**Proposta.** `uv` è un aiuto e non un requisito: chi ha già `python3` 3.10 o successivo non ne ha bisogno. `README.md` e `docs/rules.md` chiedono solo Python 3.10.

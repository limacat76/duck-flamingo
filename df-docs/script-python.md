# Lo script Python

**Requisito.** Duck Flamingo usa Python 3.9 o successivo, solo con la libreria standard. I passi che si possono scrivere in uno script Python stanno lì, e alla skill resta quello che richiede un giudizio.

`README.md` e `AGENTS.md` parlano della versione, come dice [Documentazione](eval-e-documentazione.md#documentazione).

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

**Requisito.** Se non trova Python 3.9 o successivo, `/df:df-handoff` lo dice, non cambia niente e si ferma, come `/df:df-rules-setup`.

**Requisito.** Il controllo è scritto una volta sola, in un punto comune alle regole e a `/df:df-handoff`.

**Requisito.** Il punto comune è un modulo, `plugins/df/scripts/python_version.py`. `rules.py`, `grade.py` e `handoff.py` lo importano prima di tutto il resto. Con una versione vecchia, lo script stampa una frase e si ferma prima di fare qualsiasi cosa:

```text
Duck Flamingo needs Python 3.9 or later, and this is 3.8.
```

**Perché.** La skill non deve eseguire un comando in più. Il messaggio arriva anche a chi usa `/df:df-rules` o `/df:df-grade` su una macchina dove non ha mai eseguito il setup.

**Requisito.** `/df:df-rules-setup` esegue già `rules.py setup`, che fa questo controllo, quindi il suo passo con `python3 --version` non serve più.

### La pagina sugli script

**Requisito.** Le istruzioni per la skill quando `python3` manca o è vecchio stanno in un file solo, che le altre skill collegano.

**Requisito.** Il file è `plugins/df/scripts/README.md`, accanto agli script, e dice tutto quello che serve per chiamarli:

````markdown
# How to call the scripts

`<plugin>` is the directory that contains `scripts/`, where this file is. Write its absolute path in full, and not in a variable, because the permissions for commands do not recognize a variable:

```bash
python3 <plugin>/scripts/rules.py list
```

- When a command fails, it prints one sentence and changes nothing. Report that sentence to the user.
- If `python3` is missing or too old, tell the user that Duck Flamingo needs Python 3.9 or later, change nothing, and stop.
````

**Requisito.** `df-rules/rule.md` e `df-handoff/SKILL.md` collegano questa pagina e dicono di leggerla prima di chiamare uno script. Da `rule.md` escono le due frasi che la pagina contiene già: quella su `<plugin>` e quella sui comandi che falliscono. `df-rules`, `df-grade` e `df-rules-setup` ci arrivano da `rule.md`.

**Perché.** `/df:df-handoff` ha bisogno delle stesse istruzioni, ma non del resto di `rule.md`, che parla delle regole.

# Ripartire dal design

Vale quando l'utente chiede l'handoff di una parte del design che [ha già codice](handoff.md#durante-limplementazione).

**Requisito.** La skill prepara il design senza quella parte su un branch a sé. Poi suggerisce i comandi git, e li esegue l'utente.

**Perché.** Decide l'utente che cosa fare del codice già scritto, e la skill resta semplice.

## Che cosa fa la skill

Attenzione, se l'utente per convenzione sta lavorando su feature/XYZ, i ciclo di ripartenza dal design deve tornare su feature/XYZ e il ramo abbandonato deve andare su feature/XYZ-2, -3, -4.

**Proposta.** Il branch parte dall'ultimo commit che ha cambiato il design. La skill ci mette il design ripulito e il file di handoff.

**Proposta.** È un branch e non un tag, perché deve ricevere il commit con il design ripulito, e un tag resta fermo su un commit. Il nome è quello del branch del design con un numero, come `design/csv-export-2`. La riga del worktree in `README.md` prende il nome nuovo.

**Proposta.** Se il design è cambiato anche dopo il codice della parte, il branch parte dall'ultimo commit del design che viene prima di quel codice. Il design copiato è comunque quello di adesso.

**Perché.** L'ultimo commit del design può contenere già il codice o i test della parte tolta. Il codice delle altre parti che c'era già in quel punto invece resta.

**Proposta.** La skill lavora in un worktree temporaneo in `.duck-flamingo/df-handoff/`, e lo script lo toglie alla fine. Il checkout dell'utente resta com'è, quindi non serve una conferma prima. `docs/architecture/WORKING-DIRECTORIES.md` elenca la directory.

## Che cosa dice all'utente

**Requisito.** La risposta spiega il problema: se il codice o i test della parte tolta restano sul branch, l'agente è portato a completarli, e il codice che arriva in `main` non corrisponde più al design voluto.

**Requisito.** Poi dà i comandi per mettere in un commit il codice che non lo è ancora, e per spostarsi sul design ripulito. Per esempio:

```text
cd /Users/me/work/shop
git add -A
git commit -m "wip: code before the handoff"
git switch design/csv-export-2
```

**Proposta.** La risposta dice anche queste cose:

- Quali file l'utente mette nel commit, così può escluderne qualcuno.
- Quale codice si riscrive, e quale c'è già sul branch nuovo.
- Il codice di prima resta sul branch vecchio, e `git switch` con il suo nome ci torna.
- L'implementazione riparte in una chat nuova, dopo i comandi.
- Se l'utente cambia idea, continua sul branch di adesso e cancella quello nuovo.

**Proposta.** Dopo la risposta la chat si ferma, e continua a scrivere codice solo se l'utente resta sul branch di adesso.

## Lo script e le istruzioni

**Requisito.** Le istruzioni su git stanno in un file collegato da `df-handoff/SKILL.md`. La skill lo legge solo in questo caso.

**Requisito.** La lista dei comandi la scrive uno script.

**Perché.** Così il modello non salta un passo per errore.

**Proposta.** Il file è `df-handoff/restart.md`, e lo script è `plugins/df/scripts/restart.py`, con due comandi:

| Comando | Che cosa fa |
|---|---|
| `prepare` | Riceve il primo commit con il codice della parte, se c'è. Trova il punto di partenza, crea il branch e il worktree temporaneo, ci copia il design di adesso e stampa il percorso |
| `commands` | Toglie il worktree temporaneo e stampa i comandi per l'utente, secondo lo stato del checkout. Il commit c'è solo se serve |

Fra i due, la skill toglie la parte dal design, scrive il file di handoff e fa il commit. La risposta riporta i comandi come lo script li ha stampati, e li spiega nella lingua della chat.

**Proposta.** Il ciclo di design funziona anche senza Python. Se manca, la skill segue a mano gli stessi passi, che sono in `restart.md`.

**Proposta.** Se il design è fuori dal repository, o git lo ignora, un commit di partenza non c'è. La skill toglie la parte dal design dove si trova, spiega il problema e nomina i file con il codice della parte.

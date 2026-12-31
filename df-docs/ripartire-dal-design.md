# Ripartire dal design

Vale quando l'utente chiede l'handoff di una parte del design che [ha già codice](handoff.md#durante-limplementazione).

**Requisito.** La skill prepara il design senza quella parte. Poi suggerisce i comandi git, e li esegue l'utente.

**Perché.** Decide l'utente che cosa fare del codice già scritto, e la skill resta semplice.

## I nomi dei branch

**Requisito.** Il lavoro riparte sul branch che l'utente usa già, come `feature/XYZ`. Il codice abbandonato va su `feature/XYZ-2`. Se l'utente riparte altre volte, i branch abbandonati sono `feature/XYZ-3`, `feature/XYZ-4` e così via.

**Requisito.** Il numero è il primo libero, e contano anche i branch remoti che il checkout conosce.

**Requisito.** Se il design è sul branch principale del progetto, i nomi si scambiano: il branch principale resta com'è, e il lavoro riparte su un branch nuovo.

Dividi i due casi per chiarezza: l'agente ha lavorato su un branch di sviluppo e l'agente ha lavorato nel branch dell'utente. Magari così riusciamo a semplificare.

## Che cosa fa la skill

**Proposta.** La skill mette il design ripulito e il file di handoff in un commit su un branch temporaneo, `feature/XYZ-restart`. I comandi dell'utente poi spostano `feature/XYZ` su quel commit e cancellano il branch temporaneo.

**Proposta.** Il branch temporaneo parte dall'ultimo commit che ha cambiato il design prima del codice della parte. Il design copiato è comunque quello di adesso.

**Perché.** Se il design è cambiato anche dopo, il suo ultimo commit contiene già il codice o i test della parte tolta. Il codice delle altre parti che c'era già nel punto di partenza invece resta.

**Proposta.** La skill lavora in un worktree temporaneo in `.duck-flamingo/df-handoff/`, e lo script lo toglie alla fine. Il checkout dell'utente resta com'è fino ai comandi, quindi non serve una conferma prima. `docs/architecture/WORKING-DIRECTORIES.md` elenca la directory.

## Che cosa dice all'utente

**Requisito.** La risposta spiega il problema: se il codice o i test della parte tolta restano sul branch, l'agente è portato a completarli, e il codice che arriva in `main` non corrisponde più al design voluto.

**Requisito.** Poi dà i comandi per mettere in un commit il codice che non lo è ancora, e per tornare al design ripulito.

**Proposta.** I comandi sono questi. La riga del commit c'è solo se serve:

```text
cd /Users/me/work/shop &&
git add -A && git commit -m "wip: code before the handoff" &&
git branch feature/XYZ-2 &&
git switch -C feature/XYZ feature/XYZ-restart &&
git branch -d feature/XYZ-restart
```

**Perché.** I comandi proteggono il codice dell'utente:

- Con `&&`, se il commit fallisce, per esempio per un hook, i comandi dopo non partono.
- `git switch -C` si ferma se cancellerebbe modifiche che non sono in un commit. `git reset --hard` le cancella.
- `git branch` lascia a `feature/XYZ` il suo collegamento con il branch remoto. `git branch -m` lo sposta sul branch abbandonato.

**Proposta.** La risposta dice anche queste cose:

- Quali file l'utente mette nel commit, così può escluderne qualcuno.
- Quale codice si riscrive, e quale c'è già nel punto di partenza.
- L'implementazione riparte in una chat nuova, dopo i comandi.
- Se l'utente cambia idea prima dei comandi, continua sul branch di adesso e cancella `feature/XYZ-restart`.
- Se il codice è già sul branch remoto, il prossimo push viene rifiutato e serve `git push --force-with-lease`. Se altri lavorano su quel branch, l'utente li avvisa prima.

**Proposta.** Dopo la risposta la chat si ferma, e continua a scrivere codice solo se l'utente rinuncia a ripartire.

## Lo script e le istruzioni

**Requisito.** Le istruzioni su git stanno in un file collegato da `df-handoff/SKILL.md`. La skill lo legge solo in questo caso.

**Requisito.** La lista dei comandi la scrive uno script.

**Perché.** Così il modello non salta un passo per errore.

**Proposta.** Il file è `df-handoff/restart.md`, e lo script è `plugins/df/scripts/restart.py`, con due comandi:

| Comando | Che cosa fa |
|---|---|
| `prepare` | Riceve il primo commit con il codice della parte, se c'è. Trova il punto di partenza, crea il branch temporaneo e il worktree, ci copia il design di adesso e stampa il percorso |
| `commands` | Toglie il worktree, sceglie il numero del branch abbandonato e stampa i comandi per l'utente, secondo lo stato del checkout |

Fra i due, la skill toglie la parte dal design, scrive il file di handoff e fa il commit. La risposta riporta i comandi come lo script li ha stampati, e li spiega nella lingua della chat.

**Proposta.** Il ciclo di design funziona anche senza Python. Se manca, la skill segue a mano gli stessi passi, che sono in `restart.md`.

**Proposta.** Se il design è fuori dal repository, o git lo ignora, un commit di partenza non c'è. La skill toglie la parte dal design dove si trova, spiega il problema e nomina i file con il codice della parte.

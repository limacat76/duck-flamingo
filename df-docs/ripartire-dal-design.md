# Ripartire dal design

Vale quando l'utente chiede l'handoff di una parte del design che [ha già codice](handoff.md#durante-limplementazione).

**Requisito.** La skill prepara il design senza quella parte. Poi suggerisce i comandi git, e li esegue l'utente.

**Perché.** Decide l'utente che cosa fare del codice già scritto, e la skill resta semplice.

## I due casi

**Requisito.** Le istruzioni distinguono dove l'agente ha scritto il codice:

| Caso | Dove sta il codice | Come si riparte |
|---|---|---|
| [Branch di sviluppo](#il-codice-è-su-un-branch-di-sviluppo) | Su un branch a parte, che parte da quello del design | Dal branch del design, che non ha ancora quel codice |
| [Branch dell'utente](#il-codice-è-sul-branch-dellutente) | Sullo stesso branch del design, come `feature/XYZ` | Dallo stesso branch, riportato a prima del codice |

**Requisito.** Il branch del design è quello nella riga del worktree in `df-docs/README.md`. Senza la riga, è il branch principale. Vale il primo caso quando il branch di adesso è un altro, e il codice della parte non è ancora arrivato sul branch del design con un merge.

## Che cosa dice la risposta

**Requisito.** La risposta spiega il problema: se il codice o i test della parte tolta restano sul branch, l'agente è portato a completarli, e il codice che arriva in `main` non corrisponde più al design voluto.

**Requisito.** Se c'è codice non ancora in un commit, la risposta dà i comandi per metterlo in un commit. Nel secondo caso dà anche quelli per tornare al design ripulito.

**Requisito.** La risposta dice anche queste cose:

- Quali file l'utente mette nel commit, così può escluderne qualcuno.
- Quale codice si riscrive, e quale c'è già nel punto di partenza.
- L'implementazione riparte in una chat nuova. La risposta dice in quale directory e su quale branch.

**Requisito.** Dopo la risposta la chat si ferma, e continua a scrivere codice solo se l'utente rinuncia a ripartire.

## Il codice è su un branch di sviluppo

**Requisito.** La skill toglie la parte dal design e scrive il file di handoff direttamente sul branch del design, con il solito commit. I branch tengono i loro nomi, e quello di sviluppo resta com'è, abbandonato. L'implementazione riparte dal branch del design, in un worktree nuovo.

L'unico comando per l'utente è il commit del codice che non lo è ancora:

```text
cd /Users/me/work/shop-export &&
  git add -A && git commit -m "wip: code before the handoff"
```

**Requisito.** La skill lavora nel worktree dove il branch del design è già aperto. Se non è aperto, usa il [worktree temporaneo](#il-worktree-temporaneo).

**Requisito.** Il design da ripulire è quello del branch del design. Se anche il branch di sviluppo lo ha cambiato, lo script elenca quei commit, e la skill ne riporta il contenuto.

## Il codice è sul branch dell'utente

**Requisito.** Il lavoro riparte sul branch che l'utente usa già, come `feature/XYZ`. Il codice abbandonato va su `feature/XYZ-2`. Se l'utente riparte altre volte, i branch abbandonati sono `feature/XYZ-3`, `feature/XYZ-4` e così via.

**Requisito.** Il numero è il primo libero, e contano anche i branch remoti che il checkout conosce.

**Requisito.** La skill mette il design ripulito e il file di handoff in un commit su un branch temporaneo, `feature/XYZ-restart`. I comandi dell'utente poi spostano `feature/XYZ` su quel commit e cancellano il branch temporaneo.

**Requisito.** Il branch temporaneo parte dall'ultimo commit che ha cambiato il design prima del codice della parte. Il design copiato è comunque quello di adesso.

**Perché.** Se il design è cambiato anche dopo, il suo ultimo commit contiene già il codice o i test della parte tolta. Il codice delle altre parti che c'era già nel punto di partenza invece resta.

**Requisito.** I comandi sono questi. La riga del commit c'è solo se serve:

```text
cd /Users/me/work/shop &&
  git add -A && git commit -m "wip: code before the handoff" &&
  git branch feature/XYZ-2 &&
  git switch -C feature/XYZ feature/XYZ-restart &&
  git branch -d feature/XYZ-restart
```

**Perché.** I comandi proteggono il codice dell'utente:

- Con `&&`, se il commit fallisce, per esempio per un hook, i comandi dopo non partono. In bash e in zsh, una riga che finisce con `&&` continua in quella dopo.
- `git switch -C` si ferma se cancellerebbe modifiche che non sono in un commit. `git reset --hard` le cancella.
- `git branch` lascia a `feature/XYZ` il suo collegamento con il branch remoto. `git branch -m` lo sposta sul branch abbandonato.

**Requisito.** In questo caso la risposta dice altre due cose:

- Se l'utente cambia idea prima dei comandi, continua sul branch di adesso e cancella `feature/XYZ-restart`.
- Se il codice è già sul branch remoto, il prossimo push viene rifiutato e serve `git push --force-with-lease`. Se altri lavorano su quel branch, l'utente li avvisa prima.

### Il branch dell'utente è quello principale

**Requisito.** Se il design è sul branch principale del progetto, i nomi si scambiano: il branch principale resta com'è, e il lavoro riparte su un branch nuovo.

**Requisito.** Il branch nuovo parte dal branch principale com'è adesso, e annulla solo i commit con il codice della parte. Il codice delle altre parti resta, e `main` cambia solo con il merge.

**Perché.** Il branch principale contiene ancora il codice della parte tolta. Se il branch nuovo partisse da prima di quel codice, il merge non lo toglierebbe.

**Requisito.** La skill prepara il branch nuovo con il design ripulito, e i comandi dell'utente sono questi. La riga con il commit c'è solo se c'è codice non ancora in un commit, e lo mette su un altro branch. La riga con `git revert` c'è solo se il codice della parte è già in un commit:

```text
cd /Users/me/work/shop &&
  git switch -c design/csv-export-2 && git add -A && git commit -m "wip: code before the handoff" &&
  git switch design/csv-export &&
  git revert --no-edit <commit>
```

## Il worktree temporaneo

**Requisito.** Quando serve, la skill lavora in un worktree temporaneo in `.duck-flamingo/df-handoff/`, e lo script lo toglie alla fine. Il checkout dell'utente resta com'è fino ai comandi, quindi non serve una conferma prima. `docs/architecture/WORKING-DIRECTORIES.md` elenca la directory.

## Lo script e le istruzioni

**Requisito.** Le istruzioni su git stanno in un file collegato da `df-handoff/SKILL.md`. La skill lo legge solo in questo caso.

**Requisito.** La lista dei comandi la scrive uno script.

**Perché.** Così il modello non salta un passo per errore.

**Requisito.** Il file è `df-handoff/restart.md`, e lo script è `plugins/df/scripts/restart.py`, con questi comandi:

| Comando | Che cosa fa |
|---|---|
| `prepare` | Riceve i commit con il codice della parte, se ci sono. Il primo dà il punto di partenza, e sul branch principale si annullano tutti. Dice quale dei due casi vale e stampa la directory dove la skill ripulisce il design. Se servono, crea prima il branch e il worktree temporanei, con il design di adesso |
| `commands` | Toglie il worktree temporaneo e stampa i comandi per l'utente, secondo il caso e lo stato del checkout |

Fra i due, la skill toglie la parte dal design, scrive il file di handoff e fa il commit. La risposta riporta i comandi come lo script li ha stampati, e li spiega nella lingua della chat.

**Requisito.** Duck Flamingo comincerà a usare Python. 3.10 senza estensioni. I passi che si possono scrivere in uno script Python stanno lì, e alla skill resta quello che richiede un giudizio.

**Requisito.** Lo script ha un terzo comando, `status`, che la skill esegue all'inizio di ogni handoff. Così serve a tutti gli handoff, e si chiama `handoff.py`. Stampa i fatti, senza decidere la [situazione](handoff.md#le-situazioni):

- La directory del design, e se il design c'è.
- Il branch di adesso, quello del design e quello principale.
- I commit di codice dopo l'ultimo commit del design, e i file non ancora in un commit.
- Se la directory del design e quella degli handoff sono sotto git.

La skill decide se l'argomento fa parte del design, e se il codice lo implementa.

**Requisito.** Se Python manca o è più vecchio della versione 3.10, `/df:df-handoff` lo dice, non cambia niente e si ferma, come `/df:df-rules-setup`.

Sì e seguiamo il consiglio dello zio claude web.
"Il controllo di Python lo scriverei una volta sola, in un punto comune alle regole e a df-handoff, così al prossimo giro è già pronto."

Domanda: dobbiamo rivedere le eval di df-handoff?

**Requisito.** Se il design è fuori dal repository, o git lo ignora, un commit di partenza non c'è. La skill toglie la parte dal design dove si trova, spiega il problema e nomina i file con il codice della parte.

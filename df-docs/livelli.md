# I due livelli

**Requisito.** Le regole sopravvivono al design. Quelle personali stanno nella home, quelle condivise nel progetto.

## Dove stanno

| Dove | Directory | Quanto durano |
|---|---|---|
| Design | `df-docs/rules/` | Fino alla rimozione di `df-docs/` |
| Livello personale | `~/.duck-flamingo/rules/<progetto>/` | Finché l'utente le elimina |
| Livello condiviso | `.duck-flamingo/rules/`, sotto git | Finché il team le elimina |

Qui e negli altri documenti, `df-docs/` è la [directory del design](setup.md#la-directory-del-design) del progetto, anche quando ha un altro nome.

**Requisito.** Durante un design, le regole nascono in `df-docs/rules/`, e l'utente decide quali [conservare](#conservare-le-regole) e in quale livello. Una regola si può chiedere anche [senza un design aperto](regole.md#senza-un-design-aperto).

**Requisito.** Tutti i worktree del progetto usano le stesse regole personali.

**Requisito.** Il setup delle regole propone `git init` in `~/.duck-flamingo/`. Se l'utente accetta, le skill fanno lì un commit a ogni cambio di regola.

**Perché.** Fuori da git, una regola riscritta male è persa.

**Requisito.** I commit `design:` comprendono anche `.duck-flamingo/`. Le regole condivise entrano nella pull request, dove i colleghi le leggono come il codice.

**Requisito.** Senza un design aperto, `/df:df-rules` e `/df:df-rules-setup` fanno un commit con i soli file in `.duck-flamingo/`, per esempio `rules: add SHOP-4`, secondo le convenzioni del progetto. Il push resta all'utente.

**Requisito.** Una dive scrive le sue regole nella directory `rules/` del design principale.

## Conservare le regole

**Requisito.** Prima di togliere `df-docs/`, l'agente che implementa esegue la [revisione](revisione.md) e chiede all'utente quali regole del design conservare e dove. Lo dice una riga nel `README.md` del design.

**Requisito.** La domanda arriva insieme all'esito, in un solo messaggio. Per ogni regola del design, l'agente propone una di queste scelte, e propone di conservarne al massimo una:

| Scelta | Quando la propone |
|---|---|
| Conservala nel livello abituale | È la più importante fra quelle che una pull request successiva può violare |
| Lasciala finire con il design | Tutte le altre |

**Requisito.** Il livello abituale è quello personale per chi lavora da solo e quello condiviso per un team. Lo sceglie il [setup delle regole](setup.md#il-setup-delle-regole).

**Requisito.** L'utente può indicare il livello mentre parla del design, per esempio "questa vale per tutti" o "questa solo per me". Può spostare una regola da un livello all'altro anche in seguito.

**Requisito.** Dopo la risposta, l'agente sposta i file senza cambiarne il testo. Se il progetto chiede una lingua per i suoi documenti, traduce in quella lingua le regole che passano al livello condiviso. Le regole condivise vanno in un commit a parte, prima di quello che toglie `df-docs/`.

## Quale livello vince

**Requisito.** La revisione legge entrambi i livelli. Se si contraddicono, la precedenza dipende da chi la esegue:

| Chi esegue la revisione | Che cosa vince |
|---|---|
| Chi apre la pull request | Il livello personale |
| Chi legge la pull request di un altro | Il livello condiviso |

**Perché.** Chi apre la pull request segue le proprie regole, e chi la legge la controlla con quelle del progetto.

**Requisito.** Per cambiare una regola condivisa solo per sé, l'utente ha nel livello personale un file con lo stesso nome, che contiene solo i campi diversi. `Attiva: no` sospende la regola sulla sua macchina.

**Requisito.** Quando si legge la pull request di un altro, dal file personale con lo stesso nome conta solo il `Motivo`, se la regola condivisa non lo ha. Le regole che esistono solo nel livello personale valgono come controlli in più.

**Requisito.** L'esito elenca le regole condivise sospese, anche nella descrizione della pull request.

**Requisito.** L'elenco comprende anche le regole condivise che il livello personale cambia, e i contrasti fra due regole diverse.

## Disattivare una regola

**Requisito.** L'utente disattiva una regola in parole sue, e le parole dicono per chi:

| L'utente dice | Che cosa fa l'agente |
|---|---|
| "Disattiva SHOP-2" | Chiede se vale solo per l'utente o per tutti |
| "Disattiva SHOP-2 per me" | Crea o aggiorna il file personale con lo stesso nome, con `Attiva: no` |
| "Disattiva SHOP-2 per tutti" | Aggiorna il file condiviso nel repository, con `Attiva: no` |

**Requisito.** Una regola condivisa con `Attiva: no` vale come una regola eliminata. Nessuna revisione la valuta, e nella pull request che la disattiva conta come un'[eliminazione](revisione.md#i-controlli).

**Requisito.** `Attiva: no` è la forma italiana. L'agente scrive e riconosce la sospensione nella lingua della regola.

## I motivi riservati

**Requisito.** L'agente segnala nel riassunto le regole nuove che sembrano contenere dati riservati, prima di qualsiasi push. Se l'utente conferma, il motivo resta nel livello personale, e il progetto riceve la regola senza il motivo.

**Requisito.** Il controllo riguarda solo le regole nuove. Un motivo che una persona ha scritto a mano in una regola condivisa, con un proprio commit, resta com'è.

**Requisito.** Il motivo riservato va in un file personale con lo stesso nome della regola, che contiene solo il campo `Motivo`.

**Requisito.** La descrizione della pull request e i commenti contengono solo testo del livello condiviso. Una regola personale vi compare con il codice e il giudizio, senza il testo e senza il motivo.

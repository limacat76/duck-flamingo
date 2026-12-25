# `/df:df-braindump`

**Requisito.** Una nuova skill, `skills/df-braindump/SKILL.md`, apre una chat di idee mediata dalle domande dell'agente. Le domande spingono l'utente ad andare in dettaglio, se serve, o chiedono "hai considerato questo?".

## Mode

**Requisito.** Il braindump ha un mode suo. Finisce quando l'utente lo chiede, passa a `df-mode` e produce un design con `/df:df-design`.

**Requisito.** La skill non legge `df-mode` all'inizio. Finché il braindump è attivo, una funzione descritta dall'utente è un'idea da raccogliere, non un input per il design. Le regole di `df-mode` valgono dall'uscita in poi, anche se `df-mode` era attiva prima.

**Requisito.** Chiudono il braindump una richiesta esplicita, come "scrivi il design", oppure `/df:df-design`. L'agente non propone di chiudere.

**Requisito.** Durante il braindump l'agente legge il codice e il design, e scrive solo in `df-braindump/`.

**Requisito.** L'utente può ripetere il comando a ogni messaggio. L'agente continua lo stesso braindump. Un solo messaggio può rispondere, lasciare una scelta all'agente e chiudere:

```text
/df:df-braindump voglio un pony
Agente: di che colore?
/df:df-braindump marrone
Agente: quindi uno shetland pony?
/df:df-braindump boh, fai tu, andiamo al design
```

**Requisito.** Prima di chiudere, l'agente salva nel braindump anche l'ultimo messaggio. Una scelta lasciata all'agente, come "fai tu", è una risposta e nel design diventa una proposta.

**Perché.** Come requisito, la scelta dell'agente potrebbe sfuggire a una revisione successiva.

## Voce

**Requisito.** La skill è adatta alla voce: l'utente può usarla per dettare trascrizioni vocali.

**Requisito.** In pratica:

- L'agente capisce dal contesto le parole trascritte male e la punteggiatura che manca. Non chiede conferma parola per parola. Se un dubbio cambia il senso dell'idea, può diventare una delle tre domande.
- L'utente può passare il percorso di un file con una trascrizione. L'agente ne aggiunge il testo al braindump.
- Le risposte in chat si capiscono anche ad ascoltarle: frasi brevi, una frase per domanda, niente tabelle, codice o percorsi, tranne la riga che annuncia il [worktree](#worktree-e-git).

## Domande

**Requisito.** A ogni giro l'agente prepara dieci domande e dà le tre più importanti. Le ordina dallo scope più ampio al più ristretto e, a parità di scope, per importanza. Gli scope sono:

1. rispetto a quello che è già implementato
2. allo stesso livello di dettaglio del braindump
3. a un livello più dettagliato

**Requisito.** Se non c'è codice, lo scope più ampio è lo scopo del prodotto e chi lo usa.

**Requisito.** L'agente non pressa mai l'utente a rispondere e non lo interrompe.

**Requisito.** In pratica:

- Le domande sono testo in fondo al messaggio. L'agente non usa strumenti che bloccano la chat in attesa di una scelta.
- L'agente non ripete in chat una domanda già data, non conta quelle senza risposta e non le ricorda.
- Se l'utente cambia argomento, l'agente lo segue.
- Prima delle domande, l'agente reagisce all'idea in una o due frasi, senza riassumerla.

## File

**Requisito.** Il braindump usa due file: il braindump, solo in append, e le domande aperte. Ogni domanda ha il suo perché.

**Requisito.** Nel file delle domande entrano solo le tre date all'utente. Le altre sette servono a scegliere, e l'agente le prepara di nuovo al giro dopo se sono ancora importanti.

**Perché.** Il file resta breve, e l'agente lo rilegge a ogni giro per togliere le domande obsolete.

**Requisito.** Una domanda resta nel file finché l'utente non risponde o un nuovo braindump non la rende obsoleta.

**Requisito.** I file stanno in `df-braindump/`, alla radice del progetto:

| File | Contenuto |
|---|---|
| `df-braindump/braindump.md` | Le parole dell'utente, un paragrafo per messaggio, senza tag e senza correzioni |
| `df-braindump/open-questions.md` | Domande e perché, dallo scope più ampio al più ristretto |
| `df-braindump/.gitignore` | La sola riga `*`, perché il braindump non va versionato |

**Perché.** La directory di design descrive solo che cosa implementare adesso. Il braindump invece conserva anche le idee che l'utente ha cambiato.

**Requisito.** Se l'utente cancella `.gitignore`, l'agente non lo ricrea.

**Requisito.** L'agente scrive `.gitignore` solo quando crea `df-braindump/`. Se la directory c'è e il file manca, l'ha cancellato l'utente.

**Requisito.** Quando l'utente risponde a una domanda, l'agente aggiunge al braindump la domanda in una riga e sotto la risposta, poi toglie la domanda dal file. Così una risposta come "sì, solo la prima" si capisce anche dopo.

**Requisito.** Se `df-braindump/` esiste già, l'agente continua in quei file.

## Worktree e git

**Requisito.** Il braindump non fa commit. L'unico uso di git è aprire il worktree.

**Requisito.** Il braindump apre il worktree in cui poi `/df:df-design` scrive il design.

**Requisito.** L'agente lo apre al primo messaggio senza aspettare una risposta, e dice branch e percorso in una riga. Se l'utente non lo vuole, continua nel checkout corrente.

**Perché.** Una domanda che blocca il primo messaggio interromperebbe l'utente.

**Requisito.** Se nel checkout corrente c'è già un design, o vale uno dei casi in cui il [nuovo design](nuovo-design.md) non suggerisce il worktree, l'agente non ne apre uno e lavora lì.

**Proposta.** Quando una chat nuova parte dal checkout principale, l'agente cerca prima un worktree con `df-braindump/` e senza design, e continua lì. Se ce n'è più di uno, usa il più recente e lo dice.

No. Mi aspetto che un braindump porti a un design, e che ogni design sia per una feature diversa. Se facessimo una cosa diversa "branch-creato-da-collega-che-ci-ha-lasciato" aprirebbe il braindump lì e dovresti fare ricerche costose.

**Perché.** Senza questa ricerca, ogni chat nuova aprirebbe un altro worktree e il braindump resterebbe diviso.

## Passaggio al design

**Requisito.** `/df:df-design` legge `braindump.md` e scrive il design. Le domande aperte del braindump non passano al design.

**Requisito.** `/df:df-design` non legge `df-braindump/open-questions.md`. I dubbi che trova da solo mentre scrive vanno in `open-questions.md` del design, come sempre.

**Requisito.** Se due idee nel braindump si contraddicono, vale l'ultima.

**Requisito.** Il riepilogo di `/df:df-design` avvisa che il braindump esiste solo in quel worktree e che si perde quando il worktree viene rimosso.

**Perché.** `git worktree remove` cancella i file ignorati senza avvisare.

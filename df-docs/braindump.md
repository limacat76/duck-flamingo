# `/df:df-braindump`

**Requisito.** Una nuova skill, `skills/df-braindump/SKILL.md`, apre una chat di idee mediata dalle domande dell'agente. Le domande spingono l'utente ad andare in dettaglio, se serve, o chiedono "hai considerato questo?".

## Mode

**Requisito.** Il braindump ha un mode suo. Finisce quando l'utente lo chiede, passa a `df-mode` e produce un design con `/df:df-design`.

**Requisito.** La skill non legge `df-mode` all'inizio. Finché il braindump è attivo, una funzione descritta dall'utente è un'idea da raccogliere, non un input per il design. Le regole di `df-mode` valgono dall'uscita in poi, anche se `df-mode` era attiva prima.

**Requisito.** Chiudono il braindump una richiesta esplicita, come "scrivi il design", oppure `/df:df-design`. L'agente non propone di chiudere.

**Requisito.** Durante il braindump l'agente legge il codice e il design, e scrive solo i due file del braindump.

## Domande

**Requisito.** A ogni giro l'agente prepara dieci domande e dà le tre più importanti, dallo scope più ampio al più ristretto:

1. rispetto a quello che è già implementato
2. allo stesso livello di dettaglio del braindump
3. a un livello più dettagliato

**Proposta.** Dà una domanda per livello. Se non c'è codice, la prima riguarda lo scopo del prodotto e chi lo usa.

No, l'ordine è dal più ampio al più ristretto e poi per importanza. 

**Requisito.** L'agente non pressa mai l'utente a rispondere e non lo interrompe.

**Requisito.** In pratica:

- Le domande sono testo in fondo al messaggio. L'agente non usa strumenti che bloccano la chat in attesa di una scelta.
- L'agente non ripete in chat una domanda già data, non conta quelle senza risposta e non le ricorda.
- Se l'utente cambia argomento, l'agente lo segue.
- Prima delle domande, l'agente reagisce all'idea in una o due frasi, senza riassumerla.

## File

**Requisito.** Il braindump usa due file: il braindump, solo in append, e le domande aperte. Ogni domanda ha il suo perché.

**Requisito.** Una domanda resta nel file finché l'utente non risponde o un nuovo braindump non la rende obsoleta.

**Requisito.** I file stanno in `df-braindump/`, alla radice del progetto:

| File | Contenuto |
|---|---|
| `df-braindump/braindump.md` | Le parole dell'utente, un paragrafo per messaggio, senza tag e senza correzioni |
| `df-braindump/open-questions.md` | Domande e perché, dallo scope più ampio al più ristretto |
| `df-braindump/.gitignore` | una direttiva "*" perché il braindump non è da versionare, se cancellato dall'utente in questo branch la skill non la ricrea |

**Perché.** La directory di design descrive solo che cosa implementare adesso. Il braindump invece conserva anche le idee che l'utente ha cambiato.

**Requisito.** Quando l'utente risponde a una domanda, l'agente aggiunge al braindump la domanda in una riga e sotto la risposta, poi toglie la domanda dal file. Così una risposta come "sì, solo la prima" si capisce anche dopo.

**Proposta.** L'agente non chiede dove mettere i file. Alla prima scrittura dice il percorso e ricorda di togliere la directory prima della pull request.

No, df-braindump non usa git e non committa. Il design viene assorbito dopo df-braindump.

**Requisito.** Se `df-braindump/` esiste già, l'agente continua in quei file.

## Passaggio al design

**Proposta.** Durante il braindump l'agente non fa commit. All'uscita, `/df:df-design` apre il [nuovo design](nuovo-design.md), sposta `df-braindump/` nel worktree se l'utente lo accetta, e la mette nel primo commit insieme al design.

"Durante il braindump l'agente non fa commit." <- esatto
"sposta `df-braindump/` nel worktree" <- no, facciamo in modo che df-braindump apra il worktree, in ogni caso mi aspetto che /df-braindump sia usato tipo (semplifico molto):

```
/df-braindump voglio un pony
Claude: di che colore?
/df-braindump marrone
Claude: quindi uno shetland pony?
/df-braindump boh, fai tu, andiamo al design
```

Considerala anche una skill molto vocale, da usare per fare delle trascrizioni vocali.

**Requisito.** Se due idee nel braindump si contraddicono, vale l'ultima.

**Proposta.** Le domande ancora aperte passano in `open-questions.md` del design, ognuna con una proposta dell'agente, ed escono dal file del braindump. Restano fuori quelle a cui il design risponde già.

No. /df:design rivede il design senza le domande.
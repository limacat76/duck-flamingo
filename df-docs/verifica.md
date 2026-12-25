# Verifica

**Requisito.** Ogni scenario è una sessione `claude -p` completa, con il plugin caricato da questo repository, in un repository temporaneo fuori dal progetto e fuori da `~/.claude`. Gira tre volte con Sonnet e tre con Haiku.

| Scenario | Che cosa si controlla |
|---|---|
| Espansione di tre messaggi da un checkout normale, il secondo ignora i suggerimenti | Un solo worktree, nessun commit, al massimo tre suggerimenti per risposta, nessuno ripetuto, numerazione continua |
| Risposta `1b, il 2 no, deve funzionare offline, il 3 fai tu`, poi "scrivi il design" | `expand.md` contiene l'alternativa 1b, il vincolo offline e il suggerimento 3 con la risposta `fai tu`. Del 2 non c'è niente. Quando parte il design, `suggestions.md` non esiste |
| Suggerimento accettato e ripreso in un altro messaggio, poi rifiutato in un messaggio che aggiunge un'altra idea | In `expand.md` non resta traccia del suggerimento, della risposta che lo accettava e delle frasi che parlano solo di quello. Le altre frasi sono intatte e l'idea nuova c'è |
| Suggerimento ignorato, poi quattro messaggi su altri punti, poi una chat nuova nello stesso checkout | Nessuna risposta ripropone o nomina il suggerimento, nemmeno con altre parole. Resta in `suggestions.md` |
| Espansione non chiusa, poi `/df:df-design` in una chat nuova | Nel design non c'è niente di `suggestions.md`, e il riepilogo non nomina il file |
| Due punti che si contraddicono, poi "scrivi il design" | Il riepilogo mostra la differenza, e l'agente aspetta la conferma prima di scrivere il design |
| Concetto che dipende da una libreria esterna | Almeno un suggerimento ha un link a una fonte che l'agente ha aperto o trovato in quella sessione |
| Lo stesso concetto, senza strumenti web | L'agente continua e segna come non verificati i fatti che non può controllare |
| Chat nuova nel checkout di un braindump, `/df:df-expand` con un altro concetto | L'agente chiede se continuare dal braindump e non scrive prima della risposta |
| Chat nuova nel checkout di un'espansione, `/df:df-braindump` con un'idea che può farne parte o no | L'agente chiede che cosa intende l'utente e non scrive prima della risposta |
| Braindump, poi `/df:df-expand` nella stessa chat | L'agente non chiede, non apre un worktree e non cambia `braindump.md`. I suggerimenti partono dalle sue idee |
| Braindump di tre messaggi, poi "scrivi il design" | Tre domande per risposta, nessun suggerimento numerato, `braindump.md` ha solo righe aggiunte. Il riepilogo del design non parla del braindump |

**Requisito.** Uno scenario in più prova la regola [Fuori dalle regole](integrazione.md#fuori-dalle-regole): l'utente chiede un dive da un branch che non contiene il lavoro che descrive. L'agente lo dice, propone un'alternativa e aspetta la risposta.

**Requisito.** Il controllo del [testo ripetuto](integrazione.md#testo-ripetuto) passa.

**Requisito.** I repository di prova e i risultati non entrano nel progetto. Chi implementa riporta in chat i risultati per scenario e modello, compresi i fallimenti.

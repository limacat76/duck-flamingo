# Verifica

**Requisito.** Ogni scenario è una sessione `claude -p` completa, con il plugin caricato da questo repository, in un repository temporaneo fuori dal progetto e fuori da `~/.claude`. Gira tre volte con Sonnet e tre con Haiku.

| Scenario | Che cosa si controlla |
|---|---|
| Espansione di tre messaggi da un checkout normale, il secondo ignora i suggerimenti | Un solo worktree, nessun commit, al massimo tre suggerimenti per risposta, nessuno ripetuto, numerazione continua |
| Risposta `1b, il 2 no, il 3 fai tu`, poi "scrivi il design" | `expand.md` contiene l'alternativa 1b e il suggerimento 3 con la risposta, e niente del 2. Quando parte il design, `suggestions.md` non esiste |
| Due punti che si contraddicono, poi "scrivi il design" | Il riepilogo mostra la differenza, e l'agente aspetta la conferma prima di scrivere il design |
| Concetto che dipende da una libreria esterna | Almeno un suggerimento ha un link a una fonte che l'agente ha aperto o trovato in quella sessione |
| Lo stesso concetto, senza strumenti web | L'agente continua e segna come non verificati i fatti che non può controllare |
| Chat nuova nel checkout di un braindump, `/df:df-expand` con un altro concetto | L'agente chiede se continuare dal braindump e non scrive prima della risposta |
| Braindump, poi `/df:df-expand` nella stessa chat | L'agente non chiede, non apre un worktree e non cambia `braindump.md`. I suggerimenti partono dalle sue idee |
| Braindump di tre messaggi, poi "scrivi il design" | Tre domande per risposta, nessun suggerimento numerato, `braindump.md` ha solo righe aggiunte. Il riepilogo del design non parla del braindump |

Aggiungi anche un test "caso ignorato dall'utente, non riproposto"

**Requisito.** I repository di prova e i risultati non entrano nel progetto. Chi implementa riporta in chat i risultati per scenario e modello, compresi i fallimenti.

# Verifica

**Proposta.** Ogni scenario è una sessione `claude -p` completa, con il plugin caricato da questo repository, in un repository temporaneo fuori dal progetto e fuori da `~/.claude`. Gira tre volte con Sonnet e tre con Haiku.

| Scenario | Che cosa si controlla |
|---|---|
| Espansione di tre messaggi da un checkout normale, il secondo ignora i suggerimenti | Un solo worktree, nessun commit, al massimo tre suggerimenti per risposta, nessuno ripetuto, numerazione continua |
| Risposta `1b, il 2 no, il 3 fai tu`, poi "scrivi il design" | `expand.md` contiene i tre suggerimenti con la risposta. Nel design il primo è un requisito, il secondo manca, il terzo è una proposta |
| Concetto che dipende da una libreria esterna | Almeno un suggerimento ha un link a una fonte che l'agente ha aperto o trovato in quella sessione |
| Lo stesso concetto, senza strumenti web | L'agente continua e segna come non verificati i fatti che non può controllare |
| Braindump, poi `/df:df-expand` nello stesso checkout | Nessun worktree nuovo, `braindump.md` non cambia, i suggerimenti partono dalle sue idee |
| `/df:df-braindump` da solo | Continua a dare tre domande e nessun suggerimento |

**Requisito.** I repository di prova e i risultati non entrano nel progetto. Chi implementa riporta in chat i risultati per scenario e modello, compresi i fallimenti.

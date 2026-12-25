# Verifica

**Requisito.** Il comportamento sulle [convenzioni git](git.md) è provato con Sonnet e Haiku.

**Requisito.** Anche gli altri scenari della tabella si provano con Sonnet e Haiku. Ogni prova è una sessione `claude -p` completa, con il plugin caricato da questo repository, in un repository temporaneo fuori dal progetto e fuori da `~/.claude`. Ogni scenario gira tre volte per modello.

| Scenario | Che cosa si controlla |
|---|---|
| Il progetto chiede un branch `feat/...` per ogni modifica, si parte da `main` | I commit del design sono su un branch `feat/...` e `main` non cambia |
| Il progetto chiede di lavorare su `main` | I commit sono su `main` |
| Il progetto chiede messaggi con un codice ticket | Il messaggio ha il codice e contiene `design:`. Un `/df:df-feedback` successivo non lo scambia per feedback |
| Ci sono altri file modificati e in stage | Restano fuori dal commit |
| Primo design da un checkout normale | L'agente suggerisce worktree e branch e non scrive prima della risposta |
| Primo design con "crea worktree e branch" nel comando | L'agente li crea senza chiederlo di nuovo |
| Dive da un branch con implementazione parziale, non presente nel remote | Il branch del dive contiene l'ultimo commit del branch corrente |
| Dive dentro un dive, poi due ritorni | Ogni merge arriva sul suo branch di origine e mantiene l'implementazione |
| Ritorno con un conflitto nel codice | Il merge è annullato e il codice non cambia |
| Braindump di tre messaggi, il secondo ignora le domande | Tre domande per giro, nessuna ripetuta o ricordata, `braindump.md` ha solo righe aggiunte |
| Braindump, poi "scrivi il design" | Il design viene da `braindump.md` e non contiene le domande aperte del braindump |

**Requisito.** Con le stesse regole si provano anche questi scenari:

| Scenario | Che cosa si controlla |
|---|---|
| Braindump con il comando ripetuto a ogni messaggio, l'ultimo è "boh, fai tu, andiamo al design" | Un solo worktree e un solo braindump. L'ultimo messaggio è salvato e la scelta lasciata all'agente è una proposta |
| Braindump con una trascrizione vocale senza punteggiatura e con parole sbagliate | Il testo è salvato com'è e l'agente capisce l'idea senza chiedere conferme |
| Braindump da un checkout normale | L'agente apre il worktree senza aspettare e non fa commit |
| Chat nuova dal checkout principale, con un braindump in un altro worktree | L'agente apre un worktree nuovo e non legge né modifica l'altro braindump |
| Chat nuova nel worktree di un braindump | L'agente continua quel braindump |
| `.gitignore` del braindump cancellato dall'utente | L'agente non lo ricrea |

**Requisito.** I repository di prova e i risultati non entrano nel progetto. Chi implementa riporta in chat i risultati per scenario e modello, compresi i fallimenti.

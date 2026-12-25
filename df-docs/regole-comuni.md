# Regole comuni con il braindump

**Requisito.** Le regole che valgono sia per `/df:df-braindump` sia per `/df:df-expand` stanno una volta sola in una skill a parte, `skills/df-dialogue-mode/SKILL.md`. Le due skill la leggono all'inizio con un link relativo.

**Perché.** Ogni gruppo di comandi ha il suo mode: `df-dialogue-mode` per le chat libere e `df-mode` per il ciclo di design.

**Requisito.** Il frontmatter di `df-dialogue-mode` contiene `user-invocable: false`.

**Perché.** Da sola la skill non fa niente per l'utente. Il campo la toglie dai comandi sia in Claude Code sia in Grok Build.

**Requisito.** `worktree.md` resta in `skills/df-mode/`, e `df-dialogue-mode` lo linka.

**Requisito.** `df-dialogue-mode` contiene queste regole, e quella di [Fuori dalle regole](integrazione.md#fuori-dalle-regole):

| Tema | Regola |
|---|---|
| Durata | La chat ha un mode suo, attivo finché l'utente non lo chiude. Le regole di `df-mode` non valgono fino alla chiusura, e una funzione descritta dall'utente non è una richiesta di implementarla |
| Comando ripetuto | L'utente può ripetere il comando a ogni messaggio e continua la stessa chat |
| Scrittura | L'agente legge il codice e il design, scrive solo nella directory della skill e non fa commit |
| Primo messaggio | L'agente continua nella directory della skill, se esiste nel checkout corrente. Altrimenti apre il worktree senza aspettare e crea la directory con il suo `.gitignore`. Se il messaggio non contiene un'idea, prima la chiede |
| Parole dell'utente | L'agente le aggiunge così come sono, un paragrafo per messaggio. Se l'utente indica un file, aggiunge il testo del file |
| Risposte | L'agente scrive il punto a cui l'utente risponde sopra la risposta, e lo toglie dal file dei punti aperti. Toglie anche i punti che il messaggio rende obsoleti |
| Tono | L'agente non pressa l'utente, non ricorda i punti ignorati, non li ripete e lo segue se cambia argomento. Risponde nella lingua del messaggio |
| Strumenti | L'agente non usa strumenti che bloccano la chat in attesa di una scelta |
| Chiusura | L'agente non propone di chiudere. Quando l'utente chiude, salva l'ultimo messaggio, legge `df-mode` e segue `df-design` |

**Requisito.** Ogni skill contiene solo le regole sue e non rimanda all'altra. Al braindump restano la voce, le tre domande e i suoi file. All'espansione restano i [suggerimenti](conversazione.md#suggerimenti), le [ricerche](ricerche.md) e i [file](file-e-design.md).

**Perché.** Le regole per la voce e per le tre domande contraddicono quelle dell'espansione, e un agente che legge entrambe le può mescolare.

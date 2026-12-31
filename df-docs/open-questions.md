# Domande aperte

## 1. Come si riprende lo sviluppo da capo

L'utente chiede l'handoff di una parte del design che [ha già codice](handoff.md#durante-limplementazione). Sul branch c'è anche il codice delle altre parti, forse già finite. Che cosa fa la skill dopo l'avviso?

**Proposta.** L'avviso arriva prima di cambiare i file, nello stesso messaggio che chiede dove mettere l'handoff, e la skill aspetta la risposta. Dice quale codice c'è già per quella parte, e che anche le parti finite si riscrivono.

Se l'utente conferma, la skill:

1. Crea un branch e un worktree nuovi dall'ultimo commit prima del codice dell'implementazione.
2. Ci copia il design com'è adesso, senza i file che nel frattempo sono stati cancellati, e corregge la riga del worktree in `README.md`.
3. Avvia `df-mode`, toglie la parte dal design, scrive il file di handoff e fa il commit lì.
4. Dice il percorso e il branch del worktree nuovo, dove l'implementazione riparte in una chat nuova.

Il branch di prima resta com'è, compreso il codice non ancora in un commit. Lo cancella l'utente, se vuole.

Se l'utente non conferma, la parte resta nel design e l'implementazione continua.

Troppo complicato. Meglio che lo faccia l'utente.

Dimmi se ti piace questa:
La skill brancha o tagga (non so quale sia la versione migliore) l'ultima volta che è stato toccato il design e mette il design su quel branch.
Poi all'utente da i comandi git su committare (se le cose non sono committate), spostare l'head e tornare indietro. Ma la skill, a parte creare il design ripulito, suggerisce cosa fare. Ah, mettiamo in un file collegato le istruzioni su git. Fai in modo che la lista di comandi venga scritta da uno scriptino, così la llm non salta dei passi per errore.

All'utente gli si ricorda anche il problema della "cisti" (non usiamo questo termine, è brutto).

Guarda questa, poi rivedo le altre proposal.
# La revisione

**Requisito.** Nei progetti che la attivano, la revisione valuta l'implementazione contro le regole e contro il design, prima della pull request.

**Requisito.** Anche chi legge la pull request di un altro può eseguire la revisione.

**Requisito.** Ogni regola diventa un compito di autoreview per un revisore scettico.

**Requisito.** La revisione gira sulla macchina di chi la esegue.

## Il comando

**Requisito.** La revisione è una nuova skill, `/df:df-grade`. La avvia l'utente, oppure l'agente che ha finito l'implementazione.

**Perché.** Chi attiva la revisione ha già accettato le sue sessioni.

**Requisito.** L'argomento dice che cosa valutare, e quindi [quale livello vince](livelli.md#quale-livello-vince):

| Comando | Che cosa valuta | Chi lo usa |
|---|---|---|
| `/df:df-grade` | Il branch corrente | Chi apre la pull request |
| `/df:df-grade 42` | La pull request 42, senza cambiare il checkout corrente | Chi la legge |

**Requisito.** Con la revisione attiva, il `README.md` del design dice a chi implementa: "Prima di togliere `df-docs/` e aprire la pull request, esegui `/df:df-grade` e chiedi all'utente quali regole conservare e dove. Proponi di conservare al massimo la più importante."

**Requisito.** Prima di partire, il comando dice in una riga quante regole valuta, con quanti revisori e su quale modello. Se la revisione non è attiva, propone il [setup delle regole](setup.md#il-setup-delle-regole) e si ferma. Se non ci sono regole attive, lo dice e si ferma.

## Ordine dei controlli

**Proposta.** La revisione della pull request di un altro fa tre controlli, in quest'ordine:

| Controllo | Quando | Che cosa succede se fallisce |
|---|---|---|
| 1. Le regole del branch della pull request contro quelle del branch di destinazione | Sempre | Se due regole sono in conflitto, o se la pull request elimina una regola, la revisione si ferma |
| 2. Le regole nuove contro il design del branch di destinazione | Solo se il [setup delle regole](setup.md#il-setup-delle-regole) lo attiva | L'esito lo segnala, e la revisione continua |
| 3. La pull request contro il design nuovo | Sempre | L'esito riporta i [giudizi](#lesito) |

**Proposta.** Quando si ferma al primo controllo, la revisione mostra le regole in conflitto o eliminate e chiede a chi legge se accetta il cambiamento. Dopo un sì, continua con gli altri controlli.

Facciamo il livello 1 e 3 senza "if", per il 2 vedi sotto.

**Perché.** Una pull request può eliminare una regola apposta, e in quel caso il resto va controllato lo stesso.

**Proposta.** Per il secondo controllo, il design del branch di destinazione è la sua directory `df-docs/`, se c'è, come nel branch da cui parte una dive. Altrimenti è `docs/architecture/`, o un'altra directory indicata nel setup. Se non c'è nessuna delle due, l'esito dice che il controllo è saltato.

Intendevo il design nel senso di tutto il branch sorgente, ma effettivamente sarebbe un casino.
Scartiamo il secondo livello, perché non ha senso rifare tutti i controlli su un codice che potrebbe essere enorme. Quel modo lo lancia un human in the loop o una CI con un parametro fisso apposta o una skill separata. 

Al limite al suo posto il revisore lancia le regole che sarebbero cambiate o cancellate e valuta il perché come corollario di 1.

**Proposta.** Il terzo controllo valuta il codice contro ogni regola attiva e contro il design. I punti del design che il codice non segue stanno in un elenco a parte, fuori dal voto, con file e riga.

**Proposta.** La revisione del proprio branch fa gli stessi controlli, nello stesso ordine. Il branch di destinazione è quello su cui si apre la pull request.

## Il revisore

**Requisito.** Il revisore è un subagent con un contesto nuovo, sul modello scelto nel [setup](setup.md#il-modello-del-revisore). Riceve questi materiali:

- le regole attive dei due livelli e del design, una per compito
- i documenti del design
- il diff del branch rispetto al branch di partenza, e accesso in lettura al codice

**Proposta.** Per la pull request di un altro, le regole condivise e il codice vengono dal branch della pull request. Il design viene dall'ultimo commit di quel branch che lo contiene. Se nessun commit lo contiene, il revisore usa solo le regole e il codice.

**Requisito.** Il revisore parte dall'ipotesi che la regola sia violata, e cambia idea solo davanti a una prova. Il suo compito contiene solo i materiali dell'elenco, senza il riassunto di chi ha implementato.

**Perché.** Chi ha scritto il codice tende a confermare le proprie scelte.

**Requisito.** Un solo revisore riceve fino a dieci regole. Oltre, i revisori sono più di uno, ognuno con al massimo dieci regole. Il [setup delle regole](setup.md#il-setup-delle-regole) può cambiare questo numero.

**Perché.** Ogni revisore rilegge il diff da capo, e i subagent consumano gli stessi limiti del piano.

## L'esito

**Requisito.** Ogni regola riceve un giudizio con la sua prova:

| Giudizio | Quando | Prova |
|---|---|---|
| Rispettata | Una prova lo dimostra | File e riga, oppure un comando con il suo risultato |
| Violata | Il codice la contraddice | File e riga del codice |
| Non verificabile | I materiali non bastano, oppure la parte di cui parla non esiste più | Che cosa manca |

**Perché.** Il design si butta dopo l'implementazione, a meno che non entri in `docs/architecture/`. Il codice dice che cosa succede davvero.

**Proposta.** Una regola è violata quando il danno descritto nel suo motivo si presenta in un ambiente che il progetto dichiara di supportare. Se il progetto non ne dichiara, vale l'ambiente in cui gira la revisione. Se la regola non ha un motivo, è violata quando il testo della regola prova che il branch non l'ha rispettata.

(Va meglio questa formulazione o ho capito male?)

**Requisito.** Una regola è rispettata quando il revisore ha eseguito la Verifica e il danno non si presenta.

Lasciamolo più specifico, le regole si ripetono e potrebbero diventare costose.

**Proposta.** Gli altri problemi che il revisore trova stanno in un elenco a parte, fuori dal voto, ognuno con la sua prova.

Il revisore scettico si attiene alle regole segnalate come un burocrate sovietico. Forse è il caso di dire revisore burocrate? ПРИВЕТ

**Perché.** Un revisore scettico trova quasi sempre un difetto. Se ogni difetto conta come una violazione, nessuna regola risulta rispettata e il voto non dice più niente.

**Proposta.** Se una regola non è verificabile perché la sua parte non esiste più, l'esito propone di eliminarla.

Come lo dimostri?

**Requisito.** L'esito cita ogni regola con il suo codice. Il voto è il conteggio dei giudizi: "7 regole rispettate su 9, 1 violata, 1 non verificabile".

**Requisito.** Il comando mostra l'esito e si ferma. Sul proprio branch, per ogni regola violata, l'utente sceglie se correggere il codice, correggere il design o cambiare la regola. Nello stesso messaggio, l'agente chiede quali regole del design [conservare](livelli.md#conservare-le-regole).

**Requisito.** Una regola violata è un avviso. L'esito entra nella descrizione della pull request, e la decisione resta a chi la apre.

**Requisito.** La descrizione contiene il voto e le regole che restano violate o non verificabili.

**Requisito.** Per la pull request di un altro, l'esito resta in chat e nomina anche le regole condivise che la pull request aggiunge, cambia o elimina. Diventa un commento sulla pull request se l'utente lo chiede, oppure in automatico se il setup delle regole lo prevede.

**Requisito.** L'impostazione del commento automatico sta nel repository, insieme alle regole condivise, e vale per tutto il team.

**Proposta.** Il commento automatico parte anche quando la revisione si ferma al primo controllo. Una nuova revisione della stessa pull request aggiorna il commento di chi la esegue, se c'è già.

Rivedi dopo aver rivisto i controlli.

## La prima regola

**Requisito.** La prima regola è: "`df-docs/` è cancellata prima della pull request".

**Requisito.** Vale per ogni progetto che attiva la revisione. Il setup delle regole la scrive nel livello abituale, e l'utente può sospenderla come le altre.

**Perché.** Ogni progetto che usa `df-docs/` ha lo stesso rischio, e il setup mostra subito com'è fatta una regola.

**Requisito.** Sul proprio branch, `df-docs/` esiste ancora durante la revisione. L'esito riporta allora questa regola fuori dal voto, come ultimo passo. Chi implementa la controlla dopo la rimozione, con `git ls-files <directory del design>`.

**Requisito.** Se il progetto usa un'altra [directory del design](setup.md#la-directory-del-design), la regola, il controllo e le righe per chi implementa usano quel nome. Se la directory è fuori dal repository, la regola non serve e il setup non la propone.

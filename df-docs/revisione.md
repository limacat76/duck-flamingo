# La revisione

**Requisito.** Nei progetti che la attivano, la revisione valuta design e implementazione prima della pull request.

**Requisito.** Anche chi legge la pull request di un altro può eseguire la revisione.

**Requisito.** Ogni regola diventa un compito di autoreview per un revisore scettico.

**Requisito.** La revisione gira sulla macchina di chi la esegue.

## Il comando

**Requisito.** La revisione è una nuova skill, `/df:df-grade`. La avvia l'utente, oppure l'agente che ha finito l'implementazione.

**Perché.** Chi attiva la revisione nel setup ha già accettato le sue sessioni.

**Requisito.** L'argomento dice che cosa valutare, e quindi [quale livello vince](livelli.md#quale-livello-vince):

| Comando | Che cosa valuta | Chi lo usa |
|---|---|---|
| `/df:df-grade` | Il branch corrente | Chi apre la pull request |
| `/df:df-grade 42` | La pull request 42, senza cambiare il checkout corrente | Chi la legge |

**Requisito.** Con la revisione attiva, il `README.md` del design dice a chi implementa: "Prima di togliere `df-docs/` e aprire la pull request, esegui `/df:df-grade` e chiedi all'utente quali regole conservare e dove."

Proponendo al massimo la più importante come default.

**Requisito.** Prima di partire, il comando dice in una riga quante regole valuta, con quanti revisori e su quale modello. Se la revisione non è attiva, propone `/df:df-setup` e si ferma. Se non ci sono regole attive, lo dice e si ferma.

## Il revisore

**Requisito.** Il revisore è un subagent con un contesto nuovo, sul modello scelto nel [setup](setup.md#il-modello-del-revisore). Riceve questi materiali:

- le regole attive dei due livelli e del design, una per compito
- i documenti del design
- il diff del branch rispetto al branch di partenza, e accesso in lettura al codice

**Proposta.** Per la pull request di un altro, le regole condivise e il codice vengono dal branch della pull request. Il design viene dall'ultimo commit di quel branch che lo contiene. Se nessun commit lo contiene, il revisore usa solo le regole e il codice.

- 1. obbligatorio. si valutano prima i conflitti fra le regole del branch destinazione e del branch sorgente e ci si ferma in caso di regola in conflitto o eliminazione
- 2. facoltativo. setuppabile. si valutano le regole nuove contro il design del branch destinazione. In caso di fallimento si segnala
- 3. obbligatorio si valuta la pr contro il design nuovo

In casi distribuiti (setuppabile, sta nella stessa directory delle regole) tutto questo crea un commento automatico alla PR o meno.

**Requisito.** Il revisore parte dall'ipotesi che la regola sia violata, e cambia idea solo davanti a una prova. Il suo compito contiene solo i materiali dell'elenco, senza il riassunto di chi ha implementato.

**Perché.** Chi ha scritto il codice tende a confermare le proprie scelte.

**Requisito.** Un solo revisore riceve fino a dieci regole. Oltre, i revisori sono più di uno, ognuno con al massimo dieci regole.

Configurabile default 10.

**Perché.** Ogni revisore rilegge il diff da capo, e i subagent consumano gli stessi limiti del piano.

## L'esito

**Requisito.** Ogni regola riceve un giudizio con la sua prova:

| Giudizio | Quando | Prova |
|---|---|---|
| Rispettata | Una prova lo dimostra | File e riga, oppure un comando con il suo risultato |
| Violata | Il codice la contraddice | File e riga, e quale dei due la contraddice |
| Non verificabile | I materiali non bastano, oppure la parte di cui parla non esiste più | Che cosa manca |

Ho messo il codice perché il design viene scartato a meno che non diventi parte di docs/architecture. Il design mente, il codice no.

**Requisito.** Se una regola non è verificabile perché la sua parte non esiste più, l'esito propone di eliminarla.

**Requisito.** L'esito cita ogni regola con il suo codice. Il voto è il conteggio dei giudizi: "7 regole rispettate su 9, 1 violata, 1 non verificabile".

**Requisito.** Il comando mostra l'esito e si ferma. Sul proprio branch, per ogni regola violata, l'utente sceglie se correggere il codice, correggere il design o cambiare la regola. Nello stesso messaggio, l'agente chiede quali regole del design [conservare](livelli.md#conservare-le-regole).

**Requisito.** Una regola violata è un avviso. L'esito entra nella descrizione della pull request, e la decisione resta a chi la apre.

**Requisito.** La descrizione contiene il voto e le regole che restano violate o non verificabili.

**Requisito.** Per la pull request di un altro, l'esito resta in chat e nomina anche le regole condivise che la pull request aggiunge, cambia o elimina. Diventa un commento sulla pull request solo se l'utente lo chiede.

O è un setup.

## La prima regola

**Requisito.** La prima regola è: "`df-docs/` è cancellata prima della pull request".

**Requisito.** Sul proprio branch, `df-docs/` esiste ancora durante la revisione. L'esito riporta allora questa regola fuori dal voto, come ultimo passo. Chi implementa la controlla dopo la rimozione, con `git ls-files df-docs`.

Ricordati gli override su df-docs.

**Requisito.** Se la directory del design ha un altro nome, la regola usa quel nome. Se è fuori dal repository, la regola non serve e il setup non la propone.

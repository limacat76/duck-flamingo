# La revisione

**Requisito.** Nei progetti che la attivano, la revisione valuta design e implementazione prima della pull request.

**Requisito.** Ogni regola diventa un compito di autoreview per un revisore scettico.

## Il comando

**Proposta.** La revisione è una nuova skill, `/df:df-grade`. La avvia l'utente, oppure l'agente che ha finito l'implementazione.

**Perché.** Chi attiva la revisione nel setup ha già accettato le sue sessioni.

**Proposta.** Con la revisione attiva, il `README.md` del design dice a chi implementa: "Prima di togliere `df-docs/` e aprire la pull request, esegui `/df:df-grade`."

**Proposta.** Prima di partire, il comando dice in una riga quante regole valuta, con quanti revisori e su quale modello. Se la revisione non è attiva, propone `/df:df-setup` e si ferma. Se non ci sono regole attive, lo dice e si ferma.

## Il revisore

**Proposta.** Il revisore è un subagent con un contesto nuovo, sul modello scelto nel [setup](setup.md#il-modello-del-revisore). Riceve questi materiali:

- le regole attive, una per compito
- i documenti del design
- il diff del branch rispetto al branch di partenza, e accesso in lettura al codice

**Proposta.** Il revisore parte dall'ipotesi che la regola sia violata, e cambia idea solo davanti a una prova. Il suo compito contiene solo i materiali dell'elenco, senza il riassunto di chi ha implementato.

**Perché.** Chi ha scritto il codice tende a confermare le proprie scelte.

**Proposta.** Un solo revisore riceve fino a dieci regole. Oltre, i revisori sono più di uno, ognuno con al massimo dieci regole.

**Perché.** Ogni revisore rilegge il diff da capo, e i subagent consumano gli stessi limiti del piano.

## L'esito

**Proposta.** Ogni regola riceve un giudizio con la sua prova:

| Giudizio | Quando | Prova |
|---|---|---|
| Rispettata | Una prova lo dimostra | File e riga, oppure un comando con il suo risultato |
| Violata | Il design o il codice la contraddice | File e riga, e quale dei due la contraddice |
| Non verificabile | I materiali non bastano, oppure la parte di cui parla non esiste più | Che cosa manca |

**Proposta.** Il voto è il conteggio dei giudizi: "7 regole rispettate su 9, 1 violata, 1 non verificabile".

**Proposta.** Il comando mostra l'esito e si ferma. Per ogni regola violata, l'utente sceglie se correggere il codice, correggere il design o cambiare la regola.

**Proposta.** La descrizione della pull request contiene il voto e le regole che restano violate o non verificabili.

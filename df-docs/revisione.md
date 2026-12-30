# La revisione

**Requisito.** Nei progetti che la attivano, la revisione valuta l'implementazione contro le regole e contro il design, prima della pull request.

**Requisito.** Anche chi legge la pull request di un altro può eseguire la revisione.

**Requisito.** Ogni regola diventa un compito di autoreview per un [revisore](#il-revisore).

**Requisito.** La revisione gira sulla macchina di chi la esegue.

## Il comando

**Requisito.** La revisione è una nuova skill, `/df:df-grade`. La avvia l'utente, oppure l'agente che ha finito l'implementazione.

**Perché.** Chi attiva la revisione ha già accettato le sue sessioni.

**Requisito.** L'argomento dice che cosa valutare:

| Comando | Che cosa valuta | Chi lo usa |
|---|---|---|
| `/df:df-grade` | Il branch corrente | Chi apre la pull request |
| `/df:df-grade 42` | La pull request 42, senza cambiare il checkout corrente | Chi la legge |

**Requisito.** Con la revisione attiva, il `README.md` del design dice a chi implementa: "Prima di togliere `df-docs/` e aprire la pull request, esegui `/df:df-grade` e chiedi all'utente quali regole conservare e dove. Proponi di conservare al massimo la più importante."

**Requisito.** Prima di partire, il comando dice in una riga quante regole valuta, con quanti revisori e su quale modello. Se la revisione non è attiva, propone il [setup delle regole](setup.md#il-setup-delle-regole) e si ferma. Se non ci sono regole attive, cambiate o eliminate, lo dice e si ferma.

## I controlli

**Requisito.** La revisione fa sempre due controlli, e l'esito li riporta entrambi:

| Controllo | Che cosa confronta | Che cosa riporta l'esito |
|---|---|---|
| 1. Le regole | Le regole del branch della pull request con quelle del branch di destinazione | I conflitti fra due regole, e le regole che la pull request cambia o elimina |
| 2. Il codice | Il codice della pull request con ogni regola attiva e con il design nuovo | I [giudizi](#lesito), e i punti del design che il codice non segue |

**Requisito.** Nel primo controllo, il revisore valuta anche le regole cambiate o eliminate, con il testo che hanno nel branch di destinazione. Dice se il codice le viola e se il loro motivo vale ancora.

**Requisito.** I giudizi sulle regole cambiate o eliminate stanno in un elenco a parte, fuori dal voto. Il motivo vale ancora, non vale più, oppure i materiali non bastano per dirlo, e ogni risposta ha la sua prova.

**Perché.** Una pull request può eliminare una regola apposta, e chi legge decide sapendo quale protezione si perde.

**Requisito.** I punti del design che il codice non segue stanno in un elenco a parte, fuori dal voto, con file e riga.

**Requisito.** La revisione del proprio branch fa gli stessi due controlli. Il branch di destinazione è quello su cui si apre la pull request.

**Requisito.** Se la pull request non esiste ancora, il branch di destinazione è quello principale del progetto, a meno che l'utente ne indichi un altro. Il comando lo nomina nella riga iniziale.

## Il revisore

**Requisito.** Il revisore è un subagent con un contesto nuovo, sul modello scelto nel [setup](setup.md#il-modello-del-revisore). Riceve questi materiali:

- le regole attive dei due livelli e del design, una per compito
- le regole che il branch cambia o elimina, con il testo che hanno nel branch di destinazione
- i documenti del design
- il diff del branch dal punto in cui si è staccato dal branch di destinazione, e accesso in lettura al codice

**Requisito.** Per la pull request di un altro, le regole condivise e il codice vengono dal branch della pull request. Il design viene dall'ultimo commit di quel branch che lo contiene. Se nessun commit lo contiene, il revisore usa solo le regole e il codice.

**Requisito.** Una regola del design vale finché il suo file è nel branch. Dopo la rimozione di `df-docs/`, il revisore riceve dall'ultimo commit solo i documenti del design, senza `rules/`.

**Requisito.** Il revisore parte dall'ipotesi che la regola sia violata, e cambia idea solo davanti a una prova. Il suo compito contiene solo i materiali dell'elenco, senza il riassunto di chi ha implementato.

**Perché.** Chi ha scritto il codice tende a confermare le proprie scelte.

**Requisito.** Il revisore si attiene alle regole e al design che riceve. La sua risposta contiene solo i giudizi e i punti del design che il codice non segue.

**Perché.** Un revisore trova quasi sempre un difetto. Se ogni difetto conta come una violazione, nessuna regola risulta rispettata e il voto non dice più niente.

**Requisito.** Il suo nome è "revisore burocrate", nel compito del subagent e nella documentazione. Prende una regola alla volta, esegue la sua Verifica, e chiede una prova per ogni giudizio.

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

**Requisito.** Una regola è violata quando il danno descritto nel suo motivo si presenta in un ambiente che il progetto dichiara di supportare. Se il progetto non ne dichiara, vale l'ambiente in cui gira la revisione. Se la regola non ha un motivo, è violata quando una prova nel codice del branch contraddice il suo testo.

**Requisito.** Una regola è rispettata quando il revisore ha eseguito la Verifica e il danno non si presenta.

**Perché.** Le regole si ripetono a ogni revisione, e un controllo più ampio può diventare costoso.

**Requisito.** L'esito propone di eliminare una regola quando il revisore dimostra che la sua parte non esiste più. La prova è composta da due elementi:

1. La ricerca del nome che la regola cita, come `export`, non trova niente nel branch.
2. `git log -S'export'` trova il commit che lo ha tolto, e l'esito cita quel commit.

Se il commit ha solo cambiato il nome o il posto della parte, il revisore valuta la regola nel posto nuovo. Se non trova un commit, per esempio in un clone senza la storia completa, la regola resta non verificabile e l'esito dice che cosa manca.

**Requisito.** L'esito cita ogni regola con il suo codice. Il voto è il conteggio dei giudizi: "7 regole rispettate su 9, 1 violata, 1 non verificabile".

**Requisito.** Il comando mostra l'esito e si ferma. Sul proprio branch, per ogni regola violata, l'utente sceglie se correggere il codice, correggere il design o cambiare la regola. Nello stesso messaggio, l'agente chiede quali regole del design [conservare](livelli.md#conservare-le-regole).

**Requisito.** Una regola violata è un avviso. L'esito entra nella descrizione della pull request, e la decisione resta a chi la apre.

**Requisito.** La descrizione contiene il voto e le regole che restano violate o non verificabili.

**Requisito.** La descrizione della pull request e i commenti contengono solo testo del livello condiviso. Una regola personale vi compare con il codice e il giudizio, senza il testo e senza il motivo.

**Requisito.** Per la pull request di un altro, l'esito resta in chat e nomina anche le regole condivise che la pull request aggiunge, cambia o elimina. Diventa un commento sulla pull request se l'utente lo chiede, oppure in automatico se il setup delle regole lo prevede.

**Requisito.** L'impostazione del commento automatico sta nel repository, insieme alle regole condivise, e vale per tutto il team.

**Requisito.** Il commento automatico contiene l'esito dei due controlli. Una nuova revisione della stessa pull request aggiorna il commento di chi la esegue, se c'è già.

### Dopo una correzione

**Requisito.** Dopo le correzioni, un nuovo revisore valuta solo le regole che erano violate. La descrizione della pull request contiene il voto aggiornato. Un nuovo `/df:df-grade` valuta invece tutte le regole.

**Perché.** Chi ha corretto il codice tende a confermare la propria correzione, e una revisione completa consuma di più.

**Requisito.** L'ultimo esito del branch sta in `.duck-flamingo/df-grade/`, nel checkout corrente, insieme al diff per i revisori. Questa directory contiene un `.gitignore` con la sola riga `*`: git ignora i suoi file, e continua a seguire `review.md` e `rules/` lì accanto. L'agente legge lì i giudizi precedenti, anche da una sessione nuova, e passa a `grade.py report` quelli e i nuovi.

**Perché.** Le directory nella radice, come `df-braindump/` e `df-expand/`, contengono testo che l'utente può rivedere. L'esito salvato è un dettaglio di implementazione, e la configurazione resta com'è.

## La prima regola

**Requisito.** La prima regola è: "`df-docs/` è cancellata prima della pull request".

**Requisito.** Vale per ogni progetto che attiva la revisione. Il setup delle regole la scrive nel livello abituale, e l'utente può sospenderla come le altre.

**Perché.** Ogni progetto che usa `df-docs/` ha lo stesso rischio, e il setup mostra subito com'è fatta una regola.

**Requisito.** Sul proprio branch, `df-docs/` esiste ancora durante la revisione. L'esito riporta allora questa regola fuori dal voto, come ultimo passo. Chi implementa la controlla dopo la rimozione, con `git ls-files <directory del design>`.

**Requisito.** Se il progetto usa un'altra [directory del design](setup.md#la-directory-del-design), la regola, il controllo e le righe per chi implementa usano quel nome. Se la directory è fuori dal repository, la regola non serve e il setup non la propone.

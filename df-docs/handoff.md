# `/df:df-handoff` in fase di design e fuori

**Requisito.** `/df:df-handoff` scrive un argomento in un file di handoff anche quando il progetto non ha un design.

**Perché.** La skill diventa utile anche fuori dal ciclo di design e feedback.

**Requisito.** Fuori dalla fase di design, l'handoff copre gli argomenti nati in chat e i bug trovati durante un altro lavoro. Il passaggio dello stato di una sessione, con la lista delle cose da fare, resta agli strumenti che già lo gestiscono.

**Requisito.** La skill avvia `df-mode` solo quando toglie un argomento dal design e la chat non sta scrivendo codice. Negli altri casi il lavoro della chat continua.

**Perché.** Chi chiede un handoff a metà di un altro lavoro deve poter continuare quel lavoro nella stessa chat.

## Le due situazioni

**Requisito.** `df-handoff/SKILL.md` riconosce la situazione prima di leggere `df-mode`, perché leggere `df-mode` avvia la modalità. Cerca il design nell'ordine di `df-mode`: la directory che l'utente nomina, la riga del progetto in `projects.md`, `df-docs/`. Il design c'è se la directory contiene `README.md`.

| Situazione | Come si riconosce | Che cosa fa la skill |
|---|---|---|
| L'argomento è nel design | I documenti lo contengono. Se `df-mode` è attivo nella chat, basta che sia collegato al design, per esempio un'opzione in più per un comando del design | Lo toglie dal design, requisiti e proposte, e scrive il file |
| L'argomento non è nel design | Il design non c'è, o non parla dell'argomento | Scrive solo il file |

**Requisito.** Un problema del codice non è nel design, anche quando riguarda una funzione che il design chiede.

## I passi

| Passo | L'argomento è nel design | L'argomento non è nel design |
|---|---|---|
| Regole | Legge `df-mode` e le segue. Se la chat sta scrivendo codice, segue solo quelle scritte in `df-handoff` | Segue solo quelle scritte in `df-handoff` |
| Dove va il file | Chiede e propone `df-handoff/handoff-<feature>.md` | Uguale |
| Design | Toglie l'argomento e collega la directory degli handoff | Non fa nulla e lo dice |
| Git | Un commit con il design e il file di handoff insieme | Scrive solo il file, senza commit. La risposta dice il percorso del file e che non è in un commit |
| Dopo | Continua con il resto del design o del codice | Continua il lavoro che era in corso nella chat |

**Perché.** Un handoff può essere solo la nota di un problema. Un commit per ognuno riempirebbe inutilmente il progetto dell'utente.

**Requisito.** Quando l'argomento è nel design, il commit contiene solo i file del design e il file di handoff, anche quando altri file sono già in stage. `df-handoff/SKILL.md` lo dice, insieme alla forma del messaggio: quella del progetto, oppure `design: <argomento>`.

**Requisito.** Se il file è fuori da git, o in una directory che git ignora, la risposta ricorda all'utente che non è sotto git.

**Requisito.** I passi per scrivere solo il file valgono anche quando `df-mode` è già attivo, e lo dice `df-handoff/SKILL.md`. La modalità resta attiva dopo l'handoff, e `df-mode/SKILL.md` resta com'è.

**Requisito.** Se la parte che esce dal design ha già codice o test, la risposta nomina quei file, e l'utente decide che cosa farne.

**Perché.** Se restano i test di una parte tolta, l'agente è portato a scrivere anche il codice che li fa passare.

## Il file

**Requisito.** Fuori dalla fase di design i tag sono gli stessi. È un requisito solo ciò che l'utente ha chiesto o accettato, e il resto è una proposta. `df-handoff/SKILL.md` lo dice in poche righe, con la lingua del file: quella della richiesta dell'utente.

**Perché.** Quando l'argomento nasce da una risposta dell'agente, quasi tutto il contenuto è ancora da confermare.

## La descrizione

**Requisito.** La descrizione copre le richieste generiche e dice quando parte `df-mode`.

**Requisito.** Il testo:

```text
Writes a topic to a handoff file for later, and stops raising it. In the design phase of Duck Flamingo, it also takes the topic out of the design and starts df-mode, which writes no code. Use when the user runs /df:df-handoff or asks to hand off a feature or a problem, such as "write this as a handoff".
```

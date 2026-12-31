# `/df:df-handoff` in fase di design e fuori

**Requisito.** `/df:df-handoff` scrive un argomento in un file di handoff anche quando il progetto non ha un design.

**Perché.** La skill diventa utile anche fuori dal ciclo di design e feedback.

**Requisito.** La skill avvia `df-mode` solo in fase di design. Nelle altre situazioni il lavoro della chat continua.

**Perché.** Chi chiede un handoff a metà di un altro lavoro deve poter continuare quel lavoro nella stessa chat.

## Le situazioni

**Requisito.** `df-handoff/SKILL.md` riconosce la situazione prima di leggere `df-mode`, perché leggere `df-mode` avvia la modalità. Cerca il design nell'ordine di `df-mode`: la directory che l'utente nomina, la riga del progetto in `projects.md`, `df-docs/`. Il design c'è se la directory contiene `README.md`.

**Requisito.** Le situazioni sono queste:

| Situazione | Come si riconosce | Che cosa fa la skill |
|---|---|---|
| Chat libera | Il design non c'è | Scrive solo il file |
| Fase di design | L'argomento fa parte del design, e `df-mode` è attivo nella chat o il codice del design non c'è ancora | Segue `df-mode` e toglie l'argomento dal design, requisiti e proposte |
| Dopo l'implementazione | Il design c'è, e il codice sembra implementarlo | Scrive solo il file |
| Fuori tema | Il design c'è, ma l'argomento non ne fa parte | Scrive solo il file |

Durante l'implementazione, vedi la [domanda 1](open-questions.md).

**Requisito.** La skill controlla in quest'ordine, e si ferma alla prima risposta:

1. Il design non c'è: chat libera.
2. L'argomento non fa parte del design: fuori tema. Un argomento collegato al design ne fa parte anche se nessun documento lo contiene ancora, per esempio un'opzione in più per un comando del design.
3. `df-mode` è attivo in questa chat: fase di design.
4. Altrimenti la skill confronta il design con il codice. I commit di codice dopo l'ultimo commit del design, e il codice non ancora in un commit, dicono dove guardare. Decide il codice: se fa quello che il design chiede, è dopo l'implementazione. Se non ne fa nulla, è fase di design.

**Perché.** I commit da soli non bastano. In queste situazioni, provate in repository temporanei, danno un'indicazione sbagliata o nessuna:

| Situazione | Che cosa dicono i commit | Che cosa succede davvero |
|---|---|---|
| Implementazione iniziata, senza commit | Nessun commit dopo il design | Il codice sta cambiando |
| Implementazione a metà | Commit di codice dopo il design | Manca ancora una parte |
| Design e codice nello stesso commit | Nessun commit dopo il design | Il design è implementato |
| Merge di `main` nel branch del design | Commit di codice dopo il design | Il codice è di un altro lavoro |
| Design fuori dal repository, o ignorato da git | Non c'è un confronto possibile | Lo dice solo il codice |

## I passi

**Requisito.** I passi cambiano con la situazione:

| Passo | In fase di design | Nelle altre situazioni |
|---|---|---|
| Regole | Legge `df-mode` e le segue | Segue solo quelle scritte in `df-handoff` |
| Dove va il file | Chiede e propone `df-handoff/handoff-<feature>.md` | Uguale |
| Design | Toglie l'argomento e collega la directory degli handoff | Non fa nulla e lo dice |
| Git | Un commit con il design e il file di handoff insieme | Scrive solo il file, senza commit. La risposta dice il percorso del file e che non è in un commit |
| Dopo | Continua con il resto del design | Continua il lavoro che era in corso nella chat |

**Perché.** Un handoff può essere solo la nota di un problema. Un commit per ognuno riempirebbe inutilmente il progetto dell'utente.

**Requisito.** Se il file è fuori da git, o in una directory che git ignora, la risposta ricorda all'utente che non è sotto git.

**Proposta.** I passi delle altre situazioni valgono anche quando `df-mode` è già attivo, e lo dice `df-handoff/SKILL.md`. La modalità resta attiva dopo l'handoff, e `df-mode/SKILL.md` resta com'è.

## Il file

**Requisito.** Fuori dalla fase di design i tag sono gli stessi. È un requisito solo ciò che l'utente ha chiesto o accettato, e il resto è una proposta. `df-handoff/SKILL.md` lo dice in poche righe, con la lingua del file: quella della richiesta dell'utente.

**Perché.** Quando l'argomento nasce da una risposta dell'agente, quasi tutto il contenuto è ancora da confermare.

## La descrizione

**Requisito.** La descrizione copre le richieste generiche e dice quando parte `df-mode`.

**Requisito.** Il testo:

```text
Writes a topic to a handoff file for later, and stops raising it. In the design phase of Duck Flamingo, it also takes the topic out of the design and starts df-mode, which writes no code. Use when the user runs /df:df-handoff or asks to hand off a feature or a problem, such as "write this as a handoff".
```

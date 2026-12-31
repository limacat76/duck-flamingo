# `/df:df-handoff` con e senza un design

**Requisito.** `/df:df-handoff` scrive un argomento in un file di handoff anche quando il progetto non ha un design.

**Perché.** La skill diventa utile anche fuori dal ciclo di design e feedback.

**Requisito.** Senza un design, la skill non avvia `df-mode`. Con un design aperto valgono le regole di `df-mode`.

**Perché.** Chi chiede un handoff a metà di un altro lavoro deve poter continuare quel lavoro nella stessa chat.

## Come la skill sceglie

**Requisito.** `df-handoff/SKILL.md` cerca il design prima di leggere `df-mode`, perché leggere `df-mode` avvia la modalità. Cerca nell'ordine di `df-mode`: la directory che l'utente nomina, la riga del progetto in `projects.md`, `df-docs/`. Il design c'è se la directory contiene `README.md`.

**Proposta.** Che cosa succede nei due casi:

| Passo | Con un design | Senza un design |
|---|---|---|
| Regole | Legge `df-mode` e le segue | Segue solo quelle scritte in `df-handoff` |
| Dove va il file | Chiede e propone `df-handoff/handoff-<feature>.md` | Uguale |
| Design | Toglie l'argomento e collega la directory degli handoff | Non fa nulla e lo dice |

La mia modifca perché un commit inutile quando potrebbe essere quando un agente un "c'è un problema su wizzo-jizzo".

| Commit | Il design e il file di handoff insieme | Solo il file di handoff, con il percorso passato a git |
| Dopo | Continua con il resto del design | Continua il lavoro che era in corso nella chat |

Occhio: con un design chiuso e implementato (nel momento fra l'implementazione e la merge request) conta come "senza un design"

**Proposta.** Il messaggio del commit senza un design segue le convenzioni del progetto. Se non ce ne sono, è `handoff: <subject>`.

No, niente commit, rischiamo di spammare inutilmente il progetto di un utente.

**Proposta.** Se il file è fuori da git, o in una directory che git ignora, la skill lo scrive e dice che non è sotto git.

**Proposta.** In `df-mode/SKILL.md`, la frase sui comandi che si fermano quando manca il design indica `/df:df-handoff` come eccezione. Serve quando `df-mode` è già attivo e il design non è ancora stato scritto.

Solo se è ancora necessario elencare df-handoff dentro a df-mode

## Il file

**Requisito.** Senza un design i tag sono gli stessi. È un requisito solo ciò che l'utente ha chiesto o accettato, e il resto è una proposta. `df-handoff/SKILL.md` lo dice in poche righe, con la lingua del file: quella della richiesta dell'utente.

**Perché.** Quando l'argomento nasce da una risposta dell'agente, quasi tutto il contenuto è ancora da confermare.

## La descrizione

**Requisito.** La descrizione copre le richieste generiche e dice quando parte `df-mode`:

```text
Writes a topic to a handoff file for later, and stops raising it. If the project has a Duck Flamingo design, it also takes the topic out of the design and starts df-mode, which writes no code. Use when the user runs /df:df-handoff or asks to hand off a feature or a problem, such as "write this as a handoff".
```

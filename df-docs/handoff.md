# `/df:df-handoff` con e senza un design

**Requisito.** `/df:df-handoff` scrive un argomento in un file di handoff anche quando il progetto non ha un design.

**Perché.** La skill diventa utile anche fuori dal ciclo di design e feedback.

**Requisito.** Senza un design, la skill non avvia `df-mode`. Con un design aperto valgono le regole di `df-mode`.

**Perché.** Chi chiede un handoff a metà di un altro lavoro deve poter continuare quel lavoro nella stessa chat.

## Come la skill sceglie

**Requisito.** `df-handoff/SKILL.md` cerca il design prima di leggere `df-mode`, perché leggere `df-mode` avvia la modalità. Cerca nell'ordine di `df-mode`: la directory che l'utente nomina, la riga del progetto in `projects.md`, `df-docs/`. Il design c'è se la directory contiene `README.md`.

**Requisito.** Un design già implementato, nel periodo fra la fine dell'implementazione e la pull request, conta come "senza un design".

**Proposta.** La skill riconosce un design già implementato in uno di questi due modi. Se non è chiaro, il design conta come aperto.

- La chat ha finito di implementarlo.
- Sul branch ci sono commit che cambiano il codice dopo l'ultimo commit che cambia la directory del design. Un feedback o un dive successivo cambia di nuovo quella directory, e quindi riapre il design.

**Requisito.** Che cosa succede nei due casi:

| Passo | Con un design aperto | Senza un design |
|---|---|---|
| Regole | Legge `df-mode` e le segue | Segue solo quelle scritte in `df-handoff` |
| Dove va il file | Chiede e propone `df-handoff/handoff-<feature>.md` | Uguale |
| Design | Toglie l'argomento e collega la directory degli handoff | Non fa nulla e lo dice |
| Git | Un commit con il design e il file di handoff insieme | Scrive solo il file, senza commit. La risposta dice il percorso del file e che non è in un commit |
| Dopo | Continua con il resto del design | Continua il lavoro che era in corso nella chat |

**Proposta.** Se il file è fuori da git, o in una directory che git ignora, la risposta dice che non è sotto git.

**Proposta.** `df-handoff/SKILL.md` dice che i passi senza un design valgono anche quando `df-mode` è già attivo e il design non è ancora stato scritto. `df-mode/SKILL.md` resta com'è.

**Perché.** L'istruzione sta nella skill che la usa, e basta scriverla lì.

## Il file

**Requisito.** Senza un design i tag sono gli stessi. È un requisito solo ciò che l'utente ha chiesto o accettato, e il resto è una proposta. `df-handoff/SKILL.md` lo dice in poche righe, con la lingua del file: quella della richiesta dell'utente.

**Perché.** Quando l'argomento nasce da una risposta dell'agente, quasi tutto il contenuto è ancora da confermare.

## La descrizione

**Requisito.** La descrizione copre le richieste generiche e dice quando parte `df-mode`:

```text
Writes a topic to a handoff file for later, and stops raising it. If the project has a Duck Flamingo design, it also takes the topic out of the design and starts df-mode, which writes no code. Use when the user runs /df:df-handoff or asks to hand off a feature or a problem, such as "write this as a handoff".
```

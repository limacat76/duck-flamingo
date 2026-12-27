# Il contenuto di un design

**Requisito.** Un design contiene solo ciò che si deve fare. La regola è in `docs/architecture/FOUNDATION.md` e nelle istruzioni che `/df:df-design` segue.

**Perché.** Chi implementa può prendere come idea da realizzare una cosa che il design nomina solo per escluderla.

**Requisito.** La regola entra in tre punti:

| File | Testo |
|---|---|
| `docs/architecture/FOUNDATION.md`, un principio nuovo dopo "What is refused disappears" | **The design says only what to do.** A line about what not to do puts that idea in front of the implementer, who can then build it. |
| `skills/df-mode/SKILL.md`, una riga nuova nella tabella di "Content" | \| What not to do \| "The export does not send emails" \| Write only what the software does. Keep a limit that the user asked for, and the "Mistake to avoid" column of a dive \| |
| `skills/df-design/SKILL.md`, passo 6 | Check the text for history, discarded choices, future phases, and what not to do. |

**Perché.** La tabella di `df-mode` è l'elenco che l'agente controlla prima di ogni commit, e il passo 6 di `df-design` lo richiama. Un limite chiesto dall'utente, come "la data non si esporta", è un comportamento da realizzare.

**Requisito.** La colonna "Mistake to avoid" di una dive resta.

**Perché.** Descrive un errore che l'implementazione ha già fatto, accanto al comportamento corretto e a come verificarlo.

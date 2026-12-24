# Percorsi delle directory

**Requisito.** Le skill e gli esempi scrivono `df-docs/` al posto di `/df-docs`.

**Perché.** `/df-docs` sembra un comando, oppure una directory nella root del sistema.

**Requisito.** La stessa regola vale per la directory di handoff: `df-handoff/` al posto di `/df-handoff`.

**Requisito.** `skills/duck-flamingo-mode/SKILL.md` definisce il percorso una volta: `df-docs/` è una directory nella root del progetto.

I file che contengono i percorsi da cambiare:

| File | `/df-docs` | `/df-handoff` |
|---|---|---|
| `README.md` | sì | no |
| `docs/usage.md` | sì | sì |
| `skills/duck-flamingo-mode/SKILL.md` | sì | no |
| `skills/handoff/SKILL.md` | no | sì |

La richiesta per l'implementazione diventa:

```text
Implement the design in `df-docs/`.
```

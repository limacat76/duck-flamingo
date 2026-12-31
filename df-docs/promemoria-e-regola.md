# Promemoria e regola

**Requisito.** Le skill chiariscono che un'istruzione in `AGENTS.md` e una regola di review non sono alternative:

| Dove | A chi parla | Quando | A che cosa serve |
|---|---|---|---|
| `AGENTS.md` | A chi implementa | Prima del lavoro | Ricorda che cosa fare |
| Regola di review | Al reviewer | Alla pull request | Scopre se non è stato fatto |

**Requisito.** Il chiarimento sta in una sezione nuova di `df-rules/rule.md`. Tutte le skill che scrivono una regola leggono già quel file, anche durante un design. Il testo:

```markdown
## A rule and an instruction

An instruction in `AGENTS.md` or `CLAUDE.md` and a rule about the same thing do not replace each other:

| Where | Who reads it | When | What it does |
|---|---|---|---|
| `AGENTS.md` | Who implements | Before the work | Says what to do |
| Rule | The reviewer | At the pull request | Finds out if it was not done |

When a rule comes from an instruction, leave the instruction where it is.
```

**Proposta.** La tabella di `docs/rules.md` che confronta una regola con un documento di design e con un eval ha anche la colonna dell'istruzione in `AGENTS.md`.

Quale intendi?
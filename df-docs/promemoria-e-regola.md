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

**Requisito.** Una regola serve solo ad aiutare la review della pull request.

**Requisito.** In `df-rules/rule.md`, "How to write a rule" ha un punto in più. Vale per tutte le skill che scrivono una regola:

```markdown
- Each rule makes the review slower and more expensive. What a test or an eval of the project already checks does not need a rule. The reason stays in the design.
```

## Il promemoria insieme alla regola

**Requisito.** Quando crea una regola, `/df:df-rules` propone nel riepilogo finale la riga corrispondente per `AGENTS.md`, con il suo testo. Lo fa quando valgono tutte e due le condizioni:

- La regola è condivisa.
- Il file di istruzioni del progetto non dice già la stessa cosa.

**Requisito.** La skill scrive la riga solo dopo il sì dell'utente. Durante un design, la riga diventa una proposta nei documenti, con il rimando esplicito alla regola.

## La documentazione

**Requisito.** La documentazione spiega le differenze fra un'istruzione in `AGENTS.md`, un test, una regola e un eval.

**Requisito.** La spiegazione sta in `docs/rules.md`, nella sezione "What a rule is". La tabella di quella sezione ha le colonne "Rule", "Design document" ed "Eval". Questa la sostituisce, con una riga per ogni cosa e con le istruzioni e i test in più:

```markdown
A rule is short, has one reason, and is checked in each pull request. It is different from four things that look similar:

| | Content | Example | Who uses it | When | How long it lasts |
|---|---|---|---|---|---|
| Instruction in `AGENTS.md` | What to do | When you add a command to `todo.py`, add it to `README.md` | The agent that implements | Before and during the work | Until you delete it |
| Design document | What to build now | `export` prints the tasks as CSV | The agent that implements | During the work | Until the pull request |
| Test | An input, and the exact result of the code | With two tasks, `export` prints three lines | A program, on the code | At each change of the code | As long as the code it tests |
| Rule | What has to stay true, and why | `todo.py` without arguments prints one line for each task | The reviewer, on the code of a pull request | At the pull request | Until you delete it |
| Eval | An input, and how to judge the result | A user asks for a rule in Hindi, and the skill writes it in Hindi | A check or a person, on the results of real sessions | When a skill or an agent changes | As long as the skill or the agent it tests |

An instruction and a rule about the same thing do not replace each other. The instruction reminds the agent before the work, and the rule finds out at the pull request if it was not done.
```

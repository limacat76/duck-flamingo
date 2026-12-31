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

When you create a rule, decide if who implements also needs an instruction. If so, propose its text:

- In the design phase, propose it in the design, with a link to the rule. When the user accepts it, it becomes a requirement for the implementer, who writes it in the instruction file.
- Otherwise, propose it at the end of your summary, and write it only after the user agrees.

The instruction goes in the file that the project already has:

| The project has | Where the instruction goes |
|---|---|
| Only `AGENTS.md`, or only `CLAUDE.md` | In that file |
| Both, and `CLAUDE.md` contains only `@AGENTS.md` | In `AGENTS.md` |
| Both, and `CLAUDE.md` contains something else | Ask the user which one, together with the proposal |
| Neither | Propose to create `AGENTS.md` |

Do not propose it when the rule is only for the user, or when the file already says the same.
```

**Requisito.** Una regola serve solo ad aiutare la review della pull request.

**Requisito.** In `df-rules/rule.md`, "How to write a rule" ha un punto in più. Vale per tutte le skill che scrivono una regola:

```markdown
- Each rule makes the review slower and more expensive. Do not propose a rule for what a test or an eval of the project already checks. In a design, the reason stays there. If the user asks for that rule, write it, and name in the summary the test or the eval that already covers that case.
```

## L'istruzione insieme alla regola

**Requisito.** Quando in fase di design nasce una regola, la skill valuta se serve anche un'istruzione per chi implementa. Se serve, ne propone il testo nel design, con il rimando alla regola. Quando l'utente la accetta, chi implementa la scrive nel file di istruzioni del progetto.

**Perché.** L'istruzione dice all'agente che implementa che cosa fare. Se l'agente la perde perché il suo contesto è affollato, la regola lo scopre alla review.

**Requisito.** L'istruzione va nel file di istruzioni che il progetto ha già, `AGENTS.md` o `CLAUDE.md`. Se ci sono tutti e due e `CLAUDE.md` contiene solo `@AGENTS.md`, va in `AGENTS.md`. Se `CLAUDE.md` contiene altro, la skill chiede all'utente in quale dei due, insieme alla proposta. Se non c'è nessuno dei due, la skill propone di creare `AGENTS.md`.

**Requisito.** Fuori dalla fase di design, `/df:df-rules` propone il testo dell'istruzione nel riepilogo finale, e lo scrive solo dopo il sì dell'utente.

**Requisito.** In tutti e due i casi, la skill non propone l'istruzione quando la regola è solo per l'utente, perché il file di istruzioni vale per tutti, o quando il file di istruzioni del progetto dice già la stessa cosa.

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

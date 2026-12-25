# Testo di `docs/design/FOUNDATION.md`

**Requisito.** Il contenuto del file è quello del blocco qui sotto. `AGENTS.md` lo linka con una riga, così chi cambia una skill lo legge prima. Chi implementa aggiorna i conteggi dei giri di feedback.

**Requisito.** I dati si raccolgono a mano, dai commit di feedback e dalle sessioni di prova. Il plugin non registra e non invia niente. Una riga entra nella tabella quando un uso osservato cambia o conferma una regola, e non contiene nomi né contenuti privati.

````markdown
# Foundation

This file explains the ideas behind the Duck Flamingo skills, and the observed use that supports them. Read it before you change a skill. It does not describe single features: the skills do that, and working designs are removed before the pull request.

## Three levels of input

```text
input  ->  expansion (optional)  ->  design
```

| Level | What it contains | Command |
|---|---|---|
| 1. Input | A braindump, a text file, or a free request | `/df:df-braindump`, or none |
| 2. Expansion | A concept, with the alternatives and details that the user accepted | `/df:df-expand` |
| 3. Design | Requirements, proposals, and open questions | `/df:df-design` |

The path goes in one direction. When the user seems to go back, the agent asks what they mean.

## Principles

1. **The user leads.** In a free chat, the agent does not press the user, repeat an ignored point, or propose to close.
2. **What is refused disappears.** The agent deletes a refused idea and does not note the refusal. A note about it returns in the context and pollutes it, even after `/compact`. The cost is that the agent can propose the idea again.
3. **What is ignored does not become design.** A point without an answer is not a decision.
4. **Only the user makes a requirement.** A choice left to the agent becomes a proposal, so that the next review can see it.
5. **One idea, one place.** Each braindump leads to one design, on its own branch. The agent does not search other worktrees or branches for older ideas.
6. **The rules serve the user.** When the agent sees that a rule leads the user into trouble, it says so and proposes another way, even one outside the rules.
7. **Working files are temporary.** Git is the history.

## Observed use

The sources are the feedback commits in this repository and the test sessions on `todo.py`, a small project. The feedback comes from one user. The table shows what happens, not how often it happens for everyone.

| Observation | Source | What follows |
|---|---|---|
| The user repeats the command in every message: `/df:df-braindump I want a pony`, then `/df:df-braindump brown` | Feedback | A repeated command continues the same chat |
| The user wants to dictate the braindump | Feedback | The replies of the braindump are short and clear when read aloud |
| The user collects ideas about a feature, and later wonders how to charge for it | Feedback | `/df:df-expand` asks whether to continue from the braindump |
| In 11 rounds of feedback on 4 designs, the user always wrote in the documents and never used `FEEDBACK.md` | Git history, December 2026 | Every kind of change in the documents counts as feedback |
| In 9 of those 11 rounds, the user accepted proposals by changing the tag to Requirement | Git history, December 2026 | An edited tag is an answer |
| With an expansion still open, `/df:df-design` in a new chat copied the ignored suggestions into the design in 3 of 3 sessions with Haiku and 0 of 3 with Sonnet. With `not for design` in the first lines of the file, it copied them in 0 of 16 sessions, 8 per model | Test sessions, December 2026 | `suggestions.md` starts with that frontmatter |

Add a row when an observed use changes or confirms a rule. Collect the data by hand. Do not add names or private content.
````

Ti do questi progetti dove guardare l'uso reale di duck-flamingo se ti serve per arricchire con l'uso reale.
limacat76/good-morning /Users/cat/GrokBuild/good-morning
limacat76/duck-flamingo /Users/cat/Singularities/Wondercat/Projects/duck-flamingo
limacat76/cat-tracker /Users/cat/GrokBuild/Cat-Tracker-Skills
/Users/cat/Singularities/Wondercat/Projects/cheope
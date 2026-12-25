# Documentazione

I testi per `README.md` e `docs/` sono in inglese, come chiede `AGENTS.md`.

## `README.md`

**Requisito.** La tabella dei comandi ha una riga per `/df:df-expand`, dopo `/df:df-braindump`. La frase sotto la tabella dice quando cominciare da ciascuno:

| Situazione dell'utente | Comando |
|---|---|
| Non sa ancora che cosa vuole | `/df:df-braindump` |
| Ha un concetto e vuole alternative e dettagli | `/df:df-expand` |
| Sa che cosa vuole | `/df:df-design` |

## `docs/usage.md`

**Requisito.** C'è una sezione per `/df:df-expand` dopo quella del braindump, con un esempio su `todo.py` preso da una sessione vera.

**Requisito.** La sezione spiega da dove parte l'espansione, a che cosa serve il frontmatter di `suggestions.md` e come si chiude l'espansione da una chat nuova.

**Requisito.** Dopo l'esempio, il testo è questo:

```markdown
The files are in `df-expand/`, at the root of the worktree:

| File | Content |
|---|---|
| `expand.md` | Your words, and the suggestions you accepted |
| `suggestions.md` | The suggestions you did not answer. The first lines say `not for design`, so that the agent does not use them in a design |
| `.gitignore` | Keeps the directory out of git |

When you refuse a suggestion, the agent deletes it and keeps no note of it. In a new chat, it can suggest the same thing again.

### Start from a braindump

A new idea often continues the ideas you already collected. For example, you did a braindump about a feature, and later you wonder how to charge for it. Run `/df:df-expand` in the worktree of the braindump, and the agent asks if you want to continue from there:

- **Yes**: the expansion uses the braindump and stays in the same worktree.
- **No**: the expansion starts from your message, in a new worktree.

If you run `/df:df-braindump` where an expansion is open, the agent asks what you mean: an idea for the same concept, or a new one.

You do not have to remember these rules. If a command is about to put your work in the wrong place, the agent tells you and proposes another way, even one that this page does not describe.

### Close the expansion

Write `Write the design.` or run `/df:df-design`. If two of your points contradict each other, the agent shows the difference and asks which one is valid. Then it deletes `suggestions.md` and writes the design.

From a new chat in the same worktree, run `/df:df-expand Write the design.` If you run `/df:df-design` there instead, you can miss the check for contradictions.
```

## `docs/design/FOUNDATION.md`

**Requisito.** Un file nuovo, `docs/design/FOUNDATION.md`, raccoglie le indicazioni di design del plugin, i tre livelli di input e i dati su come si usa Duck Flamingo. Il testo proposto è in [foundation.md](foundation.md).

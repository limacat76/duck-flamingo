# Test, evals, documentation, and versions

## Test

**Requirement.** A new unit test, `tests/test_invocation.py`, has a table with every skill of the two plugins and who can start it. It reads the frontmatter of each `SKILL.md`, and fails in these cases:

- The flag of a skill does not match the table.
- A skill is not in the table.
- The description of a skill with the flag contains "or asks".

| Who starts it | Skills |
|---|---|
| Only the user | The seven skills in [Invocation](invocation.md#the-flag) |
| The user or the agent | `df-design`, `df-feedback`, `df-handoff`, `df-mode` |
| Only the agent | `df-dialogue-mode` |

**Why.** The test finds a flag that someone removes by mistake, and makes the author of a new skill choose who starts it.

**Requirement.** A comment above the table gives the criterion: only the user starts a skill that changes branches, deletes text, or costs money. A skill stays open to the agent when users ask for it in plain words, or when other skills load it.

## Evals

**Requirement.** The implementer runs only the unit tests, with no eval sessions, and says so in the report.

**Why.** Every eval case starts with a typed command, which works in the same way with the flag. The change touches the files of eight skills, so a pilot would be 24 sessions, about $3.60, and a full round would go over the budget of $5.

## Documentation

**Requirement.** `docs/usage.md` says it once, after the paragraph that starts with "Type the full command name":

```markdown
Some commands start only when you type them, such as the ones that change branches, delete text, or can cost money: `/df:df-braindump`, `/df:df-expand`, `/df:df-review`, `/df:df-dive`, `/df:df-float`, and the two commands of `ddt`. To start one of them, type the command, also when the agent suggests it: a "yes" is not enough.
```

## Versions

**Requirement.** `df` becomes 0.5.1, in `plugins/df/.claude-plugin/plugin.json` and in `.grok-plugin/plugin.json`. `ddt` becomes 0.1.1.

**Why.** A new version lets the installed plugins receive the change.

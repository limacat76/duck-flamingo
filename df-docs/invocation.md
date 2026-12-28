# Invocation

## The flag

**Requirement.** These seven skills have `disable-model-invocation: true` in the frontmatter of their `SKILL.md`:

| Skill | What it does that the user must start |
|---|---|
| `df-float` | Merges a branch without asking for a confirmation |
| `df-dive` | Creates a branch, and a worktree if the user accepts it |
| `df-braindump` | Opens a worktree without asking |
| `df-expand` | Opens a worktree without asking |
| `df-review` | Reviews the whole design |
| `skills-audit` | Deletes text from the repository, and can start sessions that cost money |
| `implement-skills-eval` | Adds files to the repository, and can start sessions that cost money |

**Why.** The two skills of `ddt` are dangerous. The user always types the commands of the five skills of `df`.

With the flag, the harness behaves like this. A prototype confirmed each row in Claude Code:

| Situation | Result |
|---|---|
| The user types the command, alone or inside a sentence | The skill starts |
| A skill that started reads another `SKILL.md` or a supporting file by its path | It can read the file |
| The user answers "yes" when the agent suggests the command | The harness blocks the skill, and the agent asks the user to type the command |
| The user asks in plain words, in a new chat | The skill does not start, because the agent does not see it in its list of skills |

## The descriptions

**Requirement.** The description of each of the seven skills names only the command as the way to start it. The part "or asks Duck Flamingo to ..." or "or asks David's design tools to ..." is gone.

**Why.** A request in plain words does not start these skills.

**Requirement.** The last part of each description becomes the text below. The sentences before it stay the same.

| Skill | End of the description |
|---|---|
| `df-float` | `Use when the user runs /df:df-float.` |
| `df-dive` | `Use when the user runs /df:df-dive.` |
| `df-braindump` | `Use when the user runs /df:df-braindump.` |
| `df-expand` | `Use when the user runs /df:df-expand.` |
| `df-review` | `Use when the user runs /df:df-review. Not for code review.` |
| `skills-audit` | `Use when the user runs /ddt:skills-audit.` |
| `implement-skills-eval` | `Use when the user runs /ddt:implement-skills-eval.` |

## The suggestion of the review

`df-design` ends some summaries with a suggestion to run `/df:df-review`. Its example starts with "if you want", which invites the user to answer "yes".

**Requirement.** The suggestion tells the user to type the command. The example in `plugins/df/skills/df-design/SKILL.md` becomes:

```text
There are no open points and the design has 5 files. To look for gaps and contradictions before the implementation, type `/df:df-review`.
```

**Why.** The harness blocks a review that starts from a "yes".

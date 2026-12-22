# Plugin

**Requirement.** The product is a plugin that contains the skills. The skills are not distributed one by one.

**Requirement.** The project, its documentation, and the text of the skills are in English.

**Requirement.** The license is MIT.

## Skills

| Skill | Command | Purpose |
|---|---|---|
| `duck-flamingo-mode` | `/duck-flamingo:duck-flamingo-mode` | Rules of the cycle |
| `design` | `/duck-flamingo:design` | Write or update the design |
| `feedback` | `/duck-flamingo:feedback` | Read the user's feedback, then run design |
| `review` | `/duck-flamingo:review` | Find what the design leaves unspecified |
| `handoff` | `/duck-flamingo:handoff` | Take a topic out of the design |

**Requirement.** The commands use the plugin prefix. The documentation always shows the full name, because a harness can have its own `/design`, `/feedback`, or `/review`.

**Requirement.** The plugin contains skills only. It has no agent definition.

**Requirement.** The plugin has no scripts and no hooks. Every step needs the agent's judgment or a plain git command.

## Files

**Requirement.** The plugin runs in Claude Code and Grok Build.

**Requirement.** The repository has this layout. The implementer can change it when a plugin format needs it.

```text
.claude-plugin/plugin.json
.claude-plugin/marketplace.json
.grok-plugin/plugin.json
skills/
  duck-flamingo-mode/SKILL.md
  design/SKILL.md
  feedback/SKILL.md
  review/SKILL.md
  handoff/SKILL.md
docs/usage.md
README.md
LICENSE
```

**Requirement.** `README.md` and `docs/usage.md` say that it is better not to keep old design documents, and that `/df-docs` is removed before the pull request.

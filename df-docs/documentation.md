# Documentation

**Proposal.** `README.md` presents the repository as the home of two plugins. Duck Flamingo keeps its place at the top, and a section "David's design tools" describes `ddt`, its two commands, and when to use each one.

**Proposal.** The install sections give the commands for both plugins:

| Harness | Command for `ddt` |
|---|---|
| Claude Code | `/plugin install ddt@duck-flamingo` |
| Grok Build | `grok plugin install limacat76/duck-flamingo#plugins/ddt --trust` |

**Proposal.** The README says that the two plugins work without each other, and that `/ddt:skills-audit` and `/ddt:implement-skills-eval` start paid sessions only after the user agrees.

**Proposal.** `docs/usage.md` shows each `ddt` command with an example, as it does for `df`.

**Proposal.** `docs/architecture/EVALS.md` uses the new paths, says that a round belongs to one plugin, and says which files are identical to the template. `docs/architecture/FOUNDATION.md` says in its first paragraph that it is about `df`.

**Proposal.** `AGENTS.md` says in one line which plugin is in which directory. Its rules apply to both plugins.

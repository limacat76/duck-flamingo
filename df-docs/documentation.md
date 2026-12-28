# Documentation

**Requirement.** `README.md` presents the repository as the home of two plugins. Duck Flamingo keeps its place at the top, and a section "David's design tools" describes `ddt`, its two commands, and when to use each one.

**Requirement.** The install sections give the commands for both plugins:

| Harness | Command for `ddt` |
|---|---|
| Claude Code | `/plugin install ddt@duck-flamingo` |
| Grok Build | `grok plugin install limacat76/duck-flamingo#plugins/ddt --trust` |

**Requirement.** The README says that the two plugins work without each other.

**Requirement.** The README explains how `/ddt:skills-audit` and `/ddt:implement-skills-eval` use [sessions that cost money](sessions.md#the-user-says-yes-first): the skill does the research and the calculation, gives an estimate, and starts only after the user says yes. It also says that the budget of $5 for each branch keeps the evals from using up a paid plan, such as Claude Pro.

**Requirement.** The part about `/ddt:skills-audit` in `README.md` and in `docs/usage.md` contains the [disclaimer of the first run](skills-audit.md#the-first-run).

**Requirement.** The part about `/ddt:skills-audit` in `README.md` and in `docs/usage.md` also explains the rules about security, data loss, or money: the skill never deletes one because of the scores, a rule can then be both in the text and in a check, and the report lists these [duplicates](skills-audit.md#duplicates-of-the-protected-rules) so that you decide which copy to remove. `docs/usage.md` shows an example of this list.

**Requirement.** `docs/usage.md` shows each `ddt` command with an example, as it does for `df`.

**Requirement.** `docs/architecture/EVALS.md` uses the new paths, says that a round belongs to one plugin, says which files are identical to the template, and explains how the evals run in Grok Build.

**Requirement.** `FOUNDATION.md` moves to `docs/architecture/df/FOUNDATION.md`, because it is only about `df`.

**Requirement.** A document in `docs/architecture/` records the pattern of the working directories, which `df-braindump/`, `df-expand/`, [`ddt-skills-audit/`](skills-audit.md#the-record), and [`ddt-evals/`](evals.md#one-runner-for-two-plugins) share: a directory at the root of the checkout, with a name that says which plugin and which work it belongs to, and with a `.gitignore` that contains only the line `*`. The document gives the reason: the files of a skill stay out of the way of the user.

**Requirement.** The document is `docs/architecture/WORKING-DIRECTORIES.md`, and `AGENTS.md` links to it.

**Requirement.** `AGENTS.md` says in one line which plugin is in which directory. Its rules apply to both plugins, unless a rule names one.

**Requirement.** The rule to read `FOUNDATION.md` first names `df`.

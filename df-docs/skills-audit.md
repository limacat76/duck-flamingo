# skills-audit

**Requirement.** `/ddt:skills-audit` audits all the unstructured text that agents read in a repository. It replaces as much of it as possible with code, types, lints, and tests. Then it measures which of the remaining text earns its place in the context.

**Requirement.** The skill can run again on the same repository. [The record](#the-record) says how.

**Requirement.** The skill audits the whole repository, or only the files and directories that the user names.

**Requirement.** The skill works on a new branch that follows the convention of the project, with one commit for each group of changes.

**Why.** The skill deletes text. On a branch, the user reviews each deletion in the diff.

## 1. Inventory

**Requirement.** The skill lists every document, rule, and skill file with its size in bytes: `AGENTS.md`, skills, Cursor rules, and Markdown documents about architecture or specifications.

**Proposal.** The list also includes `CLAUDE.md` and `.claude/rules/`. It leaves out the files that git ignores, `README.md` and other pages for users, and working design directories such as `df-docs/`.

**Requirement.** The skill classifies each claim, not each file:

| Class | What the skill does |
|---|---|
| Repeats code or types | Deletes the claim |
| A machine can enforce it | Turns it into a lint, a compiler check, a typed API, or a test, then deletes the claim |
| Needs judgment | Keeps it as a candidate, only if it is concise |

## 2. Enforce and prune

**Requirement.** The enforceable rules go into the lints, the tests, or the CI first. Then the skill deletes the text that they replace.

**Requirement.** The skill breaks each new check on purpose and sees it fail, before it deletes the claim.

**Why.** A check that never fails replaces the rule only in appearance.

**Requirement.** A new check uses the tools that the project already has. If a check needs a new dependency, the skill asks the user first.

**Requirement.** The root instructions keep only what automated checks cannot catch.

## 3. Ablation

**Requirement.** Before the skill keeps any remaining instruction or skill, it runs a [blinded ablation](ablation.md).

**Proposal.** If no text is left after step 2, the skill goes directly to the report.

## 4. Report

**Requirement.** The report contains these parts:

- the scorecard
- the documents and skills that no session opened
- where extra text helped, and where it hurt

**Requirement.** The skill deletes everything that fails the prune rule. It turns each failure that repeats into a test or a lint, not into new text.

**Requirement.** The report is the last message in the chat. It also gives the bytes before and after, the cost, and the branch.

**Requirement.** A file that no session opened, inside a set that passes the prune rule, stays. The report names it, and the user decides.

**Why.** One or two tasks do not touch every topic, so a file that was not opened can still serve other work.

## The record

**Requirement.** The skill keeps its record in `.skills-audit/`, at the root of the repository and under git:

Ok, two things:
- There should be a disclaimer on first run and to in the documentation and the skill should not proceed.
- The record should be as minimal as it's possible

| File | Content |
|---|---|
| `tasks/<name>/` | The task, its rubric, and its probe tests |
| `rule.json` | The prune rule, the models, and the effort |
| `record.json` | For each audited file: its hash, its size, and the result. For each ablation: the scores, the cost, and the date |

**Requirement.** The next audit reads the record first:

- It classifies only the files whose hash changed, and the new files.
- It uses the same tasks and the same rule, so that the scores can be compared.
- It runs the ablation only if the remaining text, the tasks, the rule, or the model changed.
- If nothing changed, it says so and stops.

**Why.** Sessions on the same text cost money and give no new information.

**Proposal.** The saved sessions and the diffs go in `build/skills-audit/`, which git ignores.

No, let's use the pattern of `ddt-skills-audit/` with a .gitignore '*'. Since this is the third use in this repo record this in docs/architecture as well. The reason is: we need to stay out of the way of the user's.

## Files of the skill

**Requirement.** The agent loads each part when it needs it:

| File | Content |
|---|---|
| `SKILL.md` | The four steps, the record, and when to stop and ask |
| `classify.md` | The three classes, with examples and the kinds of check |
| `ablation.md` | How to write the tasks and the rubric, the conditions, and how to read the scorecard |
| `scripts/ablation.py` | The ablation, in Python with only the standard library |

**Why.** The steps that have to be the same in every audit are in a script, and the agent does only what needs judgment.

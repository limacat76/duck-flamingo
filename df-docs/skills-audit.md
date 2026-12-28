# skills-audit

**Requirement.** `/ddt:skills-audit` audits all the unstructured text that agents read in a repository. It replaces as much of it as possible with code, types, lints, and tests. Then it measures which of the remaining text earns its place in the context.

**Requirement.** The skill can run again on the same repository. [The record](#the-record) says how.

**Requirement.** The skill audits the whole repository, or only the files and directories that the user names.

**Requirement.** When the user names files or directories, the skill changes and deletes text only there.

**Requirement.** The skill works on a new branch that follows the convention of the project, with one commit for each group of changes.

**Why.** The skill deletes text. On a branch, the user reviews each deletion in the diff.

## The first run

**Requirement.** On the first run in a repository, the skill shows a disclaimer and stops. It changes nothing until the user agrees. The [documentation](documentation.md) contains the same disclaimer.

**Requirement.** A run is the first one when the repository has no `.skills-audit/`. The disclaimer says three things:

- The skill deletes text from the instructions, the skills, and the documents, on a new branch.
- The skill adds the directory `.skills-audit/` to the repository, under git.
- The ablation starts sessions that cost money, after a [second yes](sessions.md#the-user-says-yes-first).

## 1. Inventory

**Requirement.** The skill lists every document, rule, and skill file with its size in bytes: `AGENTS.md`, skills, Cursor rules, and Markdown documents about architecture or specifications.

**Requirement.** The list also includes `CLAUDE.md` and `.claude/rules/`. It leaves out the files that git ignores, `README.md` and other pages for users, and working design directories such as `df-docs/`.

**Requirement.** For the skills that the repository ships, such as the ones in `plugins/` here, the audit does only steps 1 and 2. The evals of `/ddt:implement-skills-eval` say if a shipped skill still works after that.

**Why.** An agent that works on the repository does not use the shipped skills, so an ablation finds them unopened and useless.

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

**Requirement.** A rule about security, data loss, or money becomes a check where possible. Otherwise the skill makes it shorter and keeps it, whatever the result of the ablation.

**Why.** One or two tasks rarely meet the rare case that such a rule prevents, for example "ask before you go over the budget".

**Requirement.** When a check covers only a part of such a rule, the text keeps the whole rule, and the check is an addition. The skill can use fewer words, but the rule covers the same cases.

**Why.** If the text keeps only the part that the check does not cover, the cases that the check misses have no rule. For example, a test of one command does not stop another command from printing a token.

**Requirement.** In a shipped skill, the audit deletes a claim only if something in the same plugin replaces it, such as a script that the skill runs or another text that the skill reads.

**Why.** A shipped skill runs in other repositories, where the checks of this repository do not exist.

## 3. Ablation

**Requirement.** Before the skill keeps any remaining instruction or skill, it runs a [blinded ablation](ablation.md). The only exceptions are the shipped skills, the rules about security, data loss, or money, and the [minimal root instructions](ablation.md#the-minimal-root-instructions).

**Requirement.** If no text is left after step 2, the skill goes directly to the report.

**Requirement.** If the user says no to the sessions, the remaining text stays, and the report says that no ablation ran. The next audit offers the ablation again, also when nothing changed.

## 4. Report

**Requirement.** The report contains these parts:

- the scorecard
- the documents and skills that no session opened
- where extra text helped, and where it hurt
- the rules about security, data loss, or money that stayed as text, with their [duplicates](#duplicates-of-the-protected-rules)

**Requirement.** The skill deletes everything that fails the [prune rule](ablation.md#the-prune-rule). It turns each failure that repeats into a test or a lint, not into new text.

**Requirement.** The report is the last message in the chat. It also gives the bytes before and after, the cost, and the branch.

**Requirement.** A file that no session opened, inside a set that passes the prune rule, stays. The report names it, and the user decides.

**Why.** One or two tasks do not touch every topic, so a file that was not opened can still serve other work.

### Duplicates of the protected rules

**Requirement.** The report names each rule about security, data loss, or money that is in more than one place: as text and as a check, or in two texts. For each one, it gives the file and the line of every copy, and says which cases only the text covers.

**Requirement.** [Step 2](#2-enforce-and-prune) deletes the text only when a check covers the whole rule. The skill keeps all the other copies. The implementer who works on the branch reads the list and decides which copy to remove.

**Why.** Two copies of a rule can start to say different things.

## The record

**Requirement.** The skill keeps its record in `.skills-audit/`, at the root of the repository and under git. The record is as small as possible: it holds only what the next audit reads.

**Requirement.** These are the files:

| File | Content |
|---|---|
| `tasks/<name>/` | The task, its rubric, and its probe tests |
| `rule.json` | The prune rule, the models, and the effort |
| `record.json` | The hash of each audited file. For the last ablation: the hash of the tasks and the rule, the median of each condition, and the average cost of a session |

**Why.** Git already has the sizes, the dates, and the deleted text.

**Requirement.** The next audit reads the record first:

- It classifies only the files whose hash changed, and the new files.
- It uses the same tasks and the same rule, so that the scores can be compared.
- It runs the ablation only if the remaining text, the tasks, the rule, or the model changed.
- If nothing changed, it says so and stops, unless the user [said no](#3-ablation) to the last ablation.

**Why.** Sessions on the same text cost money and give no new information.

**Requirement.** If a task did not [count](ablation.md#the-prune-rule) in the last ablation, the next audit replaces it with a harder one and offers the ablation again, also when nothing changed.

**Why.** With the same task, the next ablation is inconclusive again.

**Requirement.** The saved sessions and the diffs go in `ddt-skills-audit/`, at the root of the checkout. The skill creates it with a `.gitignore` that contains only the line `*`.

**Why.** The files of the skill stay out of the way of the user, and the `.gitignore` of the project does not change.

## Files of the skill

**Requirement.** The agent loads each part when it needs it:

| File | Content |
|---|---|
| `SKILL.md` | The disclaimer, the four steps, the record, and when to stop and ask |
| `classify.md` | The three classes, with examples and the kinds of check |
| `ablation.md` | How to write the tasks and the rubric, the conditions, and how to read the scorecard |
| `scripts/ablation.py` | The ablation, in Python with only the standard library |

**Why.** The steps that have to be the same in every audit are in a script, and the agent does only what needs judgment.

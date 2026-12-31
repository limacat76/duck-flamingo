# How to use Duck Flamingo and David's design tools

The commands of Duck Flamingo (`df`) come first. The ones of [David's design tools](#davids-design-tools) (`ddt`) are at the end.

The examples come from real test sessions. The project is `todo.py`, a small command-line task list.

Type the full command name, such as `/df:df-design`. Your agent can have its own `/design`, `/feedback`, or `/review`, and the `df-` in each name keeps the commands apart.

Some commands start only when you type them, such as the ones that change branches, delete text, or can cost money: `/df:df-braindump`, `/df:df-expand`, `/df:df-review`, `/df:df-dive`, `/df:df-float`, and the two commands of `ddt`. To start one of them, type the command, also when the agent suggests it: a "yes" is not enough.

## `/df:df-setup`: choose the design directory

You can choose once where the designs of a project go, before the first one:

```text
/df:df-setup Keep the design in design-notes.
```

Without a directory in the command, the agent asks and proposes `df-docs/`. It then writes one line in `~/.duck-flamingo/projects.md`, and creates nothing else. If you skip this command, the first `/df:df-design` asks and writes the same line. [Use another design directory](#use-another-design-directory) shows the file.

To try the commands without touching your own settings, give a session another directory in place of `~/.duck-flamingo/`:

```text
DUCK_FLAMINGO_HOME="$(mktemp -d)" claude
```

## `/df:df-braindump`: collect your ideas

Use the braindump when you do not know yet what you want. Type or dictate your ideas, in any order.

```text
/df:df-braindump I want todo.py to remind me of things. A due date on every task, and the late ones in red.
```

The agent opens a [worktree](#the-worktree), saves your words, reacts, and asks three questions:

```text
Should todo.py reach out to you on its own, or is it enough to see the late tasks when you run it?

When you add a task and give no date, what should happen?

What should happen to the tasks you already saved, which have no date?
```

You can ignore the questions, answer one of them, or change the subject. Here the user continues with `The date is only a day, no time. I look at the list in the morning.`

You can repeat the command in every message, or leave it out. You can also pass the path of a file with a transcript.

The files are in `df-braindump/`, at the root of the worktree:

| File | Content |
|---|---|
| `braindump.md` | Your words, exactly as you wrote them |
| `open-questions.md` | The questions that you did not answer, each with its reason. The first line tells the agent not to use them in a design or an expansion |
| `.gitignore` | Keeps the directory out of git |

To close the braindump, write `Write the design.` or run `/df:df-design`. The agent turns `braindump.md` into a design. The questions you ignored do not go into it.

In a new chat, open the same worktree and pass the directory: `/df:df-design df-braindump/`.

The braindump exists only in that worktree. If you remove the worktree, git deletes the braindump without a warning.

## `/df:df-expand`: expand a concept

Use the expansion when you have a concept, and you want alternatives and details before the design. It is optional.

```text
/df:df-expand I want due dates in todo.py. I look at the list in the morning, and the late tasks are red.
```

The agent opens a [worktree](#the-worktree), saves your words, and gives at most three suggestions. When a suggestion depends on a fact, such as what a library allows, the agent looks it up and links the source. In this session, shortened here, it suggested:

```text
1. How you write a due date:
   a. add Pay the rent --due 2027-03-01. It's never ambiguous, but it's long to type.
   b. add Pay the rent --due friday, which also accepts today, tomorrow and a full date. It's quicker to type, but the program needs rules for what each word means.
   I recommend b: short dates make adding a task quick, and --due stops a weekday in the task text from becoming a date by mistake.

2. Today's tasks: a task due today is yellow, and turns red from the next day.

3. Order of the list: late tasks first, then today's, then other dated tasks by date, then tasks without a date.
```

Answer with the numbers and the letters, in your own words:

```text
1b, no to 2, a late task is enough. You choose 3
```

`expand.md` now contains alternative b of suggestion 1, suggestion 3, and your answer. Suggestion 2 is gone. The agent continues with suggestions 4, 5, and 6. You can also ignore the suggestions, or change the subject.

The files are in `df-expand/`, at the root of the worktree:

| File | Content |
|---|---|
| `expand.md` | Your words, and the suggestions you accepted |
| `suggestions.md` | The suggestions you did not answer. The first line tells the agent not to use them in a design |
| `.gitignore` | Keeps the directory out of git |

When you refuse a suggestion, the agent deletes it and keeps no note of it. In a new chat, it can suggest the same thing again.

### Start from a braindump

A new idea often continues the ideas you already collected. For example, you did a braindump about a feature, and later you wonder how to charge for it. Run `/df:df-expand` in the worktree of the braindump, and the agent asks if you want to continue from there:

- **Yes**: the expansion uses the braindump and stays in the same worktree.
- **No**: the expansion starts from your message, in a new worktree.

If you run `/df:df-braindump` where an expansion is open, the agent asks what you mean: an idea for the same concept, or a new one.

### Close the expansion

Write `Write the design.` or run `/df:df-design`. If two of your points contradict each other, the agent shows the difference and asks which one is valid. Then it deletes `suggestions.md` and writes the design.

From a new chat in the same worktree, run `/df:df-expand Write the design.` You can also pass the directory to the design, with `/df:df-design df-expand/`, but then you can miss the check for contradictions. If the expansion started from a braindump, pass both directories: `/df:df-design df-braindump/ df-expand/`.

## `/df:df-design`: write the design 🦆

Pass a description, a transcript, the path of a file with your notes, or the directory of a braindump or an expansion.

```text
/df:df-design todo.py needs an export to CSV, so I can open my tasks in a spreadsheet. The columns are text and done. Tasks also need a due date.
```

The first time, the agent asks which directory to use and proposes `df-docs/`. In the same message, it suggests a [worktree](#the-worktree). After you answer, it writes and commits these files:

```text
df-docs/README.md
df-docs/csv-export.md
df-docs/due-date.md
df-docs/open-questions.md
```

Each point in the documents has a tag:

| Tag | Meaning |
|---|---|
| **Requirement** | You asked for it, or you accepted it |
| **Proposal** | The agent chose it, and you have not confirmed it yet |
| **Why** | The reason for a requirement or a proposal |

For example, `df-docs/csv-export.md` contains:

```markdown
**Requirement.** `todo.py` exports the tasks to CSV.

**Why.** To open the tasks in a spreadsheet.

**Proposal.** `python todo.py export tasks.csv` writes all tasks, done and not done, to the named file. It replaces the file if it exists.
```

The documents use the language of your request.

### The worktree

A worktree is a second checkout of your repository, with its own branch. The design and its pull request stay on that branch, and your main checkout does not change. The agent that implements the design can work in another local worktree.

For each new design, the agent suggests one and waits for your answer:

```text
Worktree: I suggest a new branch, `design/csv-export`, in a worktree at `.claude/worktrees/csv-export`.
```

If you refuse, the agent writes the design in the current checkout. To skip the question, say what you want in the command, such as `create the worktree and the branch` or `no worktree`. The agent does not suggest a worktree when you are already in one, unless you open a dive.

The name of the branch, the commit messages, and pushes follow the conventions of your project, for example the ones in `CLAUDE.md`. If your project has none, the agent uses `design/<name>` for the branch, starts its messages with `design:`, and does not push.

Open the chat for the implementation in the worktree. The summary of the agent gives you the path.

## `/df:df-suggest`: compare more designs

Use it when you know what you want, and the shape is still open.

```text
/df:df-suggest Sometimes I mark the wrong task as done, and todo.py should let me take it back.
```

It works like `/df:df-design`, and also writes three alternatives. Say a number to have more or fewer. Two alternatives always differ in something that you notice when you use the program:

```text
df-docs/proposals/1-undo-command.md
df-docs/proposals/2-done-toggles.md
df-docs/proposals/3-ask-before-done.md
```

The first question in `open-questions.md` compares them in a table and gives a recommendation. Answer it like any other question, and run `/df:df-feedback`:

| Your answer | What changes |
|---|---|
| `ANNA: the 2` | The choices of alternative 2 become requirements |
| `ANNA: the 2, with the message of the 1` | The parts you named become requirements. If they contradict each other, the agent asks |
| `ANNA: the 2, and hand off the 3` | Alternative 3 also goes in a [handoff](#dfdf-handoff-save-a-topic-for-later) file |
| `ANNA: none, I do not want a new command` | Your reason becomes a requirement, and the agent proposes new alternatives |

After a choice, `df-docs/proposals/` is gone.

## `/df:df-feedback`: update the design 🦩

Give your feedback in any of these ways:

- Write a comment in a document, such as `ANNA: ok` under a proposal or a question.
- Add a `FEEDBACK.md` file to the design directory.
- Edit or delete the text of the documents.

In the example, the user writes this line under the proposal for the `export` command:

```text
ANNA: no, I want it on the screen by default, and a file with --output
```

In `open-questions.md`, the user also writes `ANNA: ok` under "Is the due date optional?". Then the user commits the changes and passes the hash:

```text
/df:df-feedback 0d516c7
```

The agent reports each point in the chat and updates the documents. The comments are gone, the answered questions leave `open-questions.md`, and `df-docs/csv-export.md` now contains:

```markdown
**Requirement.** `export` prints the CSV on the screen. With `--output`, it writes the CSV to a file.
```

The commit is `design: apply feedback 0d516c7`.

You do not have to commit your feedback first. Without a hash, the agent reads your uncommitted changes in the design directory. It commits them with the message `feedback` before it applies them, so that your comments stay in git.

## `/df:df-review`: check the design

```text
/df:df-review
```

The agent looks for two things: gaps where two implementers could build things that behave differently, and documents that contradict each other. It does not list possible errors or edge cases. Those are cheaper to find in running code.

In the example, a requirement in `csv-export.md` says that the due date is not exported, but the table below it still has a `due` column. The agent shows the contradiction and the text it would write, and changes no file. You choose:

| Your answer | What changes in `df-docs/` |
|---|---|
| Ok | The change goes into the document as a requirement. Here, the `due` row leaves the table |
| Accept the risk | The document says that the implementer chooses this part |
| Hand it off | The topic moves to a handoff file |

If the agent finds nothing, it says so and stops.

When the design has no open questions, no unconfirmed proposals, and at least four files besides `README.md` and `open-questions.md`, the agent suggests this command at the end of `/df:df-design` or `/df:df-feedback`, and you can ignore the suggestion.

## `/df:df-handoff`: save a topic for later

Use handoff when you do not want to deal with a topic right now. The topic can be a feature you asked for, or a problem that the agent found. It works with and without a design.

### A topic of the design

```text
/df:df-handoff the problem about the due date
```

The agent asks where to put the file and proposes `df-handoff/handoff-due-date.md`. You can name any other directory. After you answer:

- `df-handoff/handoff-due-date.md` contains all the requirements of the topic
- `df-docs/due-date.md` is gone, and `csv-export.md` no longer has the `due` column
- `df-docs/README.md` links the handoff directory

The agent does not raise the topic again, in this chat or in a new one.

If the topic already has code or tests, the agent names those files, and you decide what to do with them.

### A topic outside the design

You can also hand off an idea from a chat, or a bug that you find during other work. You do not need a design. For example, the agent is changing the `add` command of `todo.py`, and you notice another problem:

```text
/df:df-handoff `done 99` ends with a traceback when there is no task 99, in df-handoff
```

The agent writes the problem in a file in `df-handoff/`. It does not commit the file, and it tells you so. If you have a design, the design does not change. Then you continue with the `add` command in the same chat.

You can also ask in your own words, such as "write this as a handoff in later/". In the file, a requirement is only what you asked for or accepted. The ideas of the agent are proposals.

To hand over the state of a whole session, with its list of things to do, use the tools that your harness has for it.

### The handoff directory

A handoff file says what you want and why, if you gave a reason. It describes how to build it only in broad terms, because the code will have changed when someone resumes the topic.

Before the pull request, move the files to where your team tracks future work. There is no fixed rule: you can also leave the directory in the repository.

## `/df:df-dive`: specify one part better

Use a dive when the agent implemented a part of the design and got it wrong. A dive is a small design inside the design, on its own branch.

In the example, `todo.py` already has due dates, on the branch `feat/due-dates`:

```text
/df:df-dive when-a-task-is-late The list is wrong. A task that is due today is already red, and the tasks I finished stay red forever.
```

`when-a-task-is-late` is the name of the dive. You can leave it out and only describe the part: the agent proposes a name, and you can change it in your answer.

If the work is on another branch, the agent names that branch, proposes to start the dive there, and waits for your answer.

The agent proposes the branch `design/when-a-task-is-late` and a worktree. After you answer, it writes and commits the dive in `df-docs/when-a-task-is-late/`. The dive says what is correct, which mistake to avoid, and how to check it:

| Correct behavior | Mistake to avoid | How to check it |
|---|---|---|
| A task due today is not red | Comparing with "today or earlier" | Check script, line `today` |
| A task that is done is never red | Looking only at the date | Check script, line `finished` |
| A task that is not done and was due yesterday is red | Removing the red from every task | Check script, line `yesterday` |

The agent also ran the check on the current code. The lines `today` and `finished` printed `WRONG`, which are the two mistakes that the user described.

While you are on the branch of the dive, `/df:df-feedback`, `/df:df-review`, and `/df:df-handoff` work on the dive. To implement it, open a new chat in its worktree. A dive can contain other dives.

## `/df:df-float`: merge the dive back

When you are satisfied with the dive, run this command in its worktree:

```text
/df:df-float
```

The agent merges the branch of the dive into the branch it came from, with the implementation if there is one:

```text
*   ab90df3 design: lesson learned from when-a-task-is-late
|\  
| * fa587a5 feat: a task is late from the day after its due date
| * d316f8d design: when a task is late
|/  
* 2e169b8 feat: due dates
```

The files of the dive stay in `df-docs/when-a-task-is-late/`. The agent lists the points that are still open, and gives you the commands to remove the worktree and the branch.

If the merge has a conflict in the code, the agent cancels the merge, names the files, and asks you how to proceed.

After the merge, run `/df:df-review`, and then implement the design in a new chat.

## `/df:df-rules-setup`, `/df:df-rules`, and `/df:df-grade`: keep the reasons and check them

These commands turn some of your reasons into rules, and check each pull request against them. They are off until you turn them on:

```text
/df:df-rules-setup I work alone.
/df:df-rules deactivate SHOP-2 for me
/df:df-grade
```

[rules.md](rules.md) explains what a rule is, who sees it, and what a review looks like.

## Start the implementation

When the design is ready, open a new chat and type:

```text
Implement the design in `df-docs/`.
```

A new chat saves context tokens, and the topics you handed off do not distract the agent.

If you ask for the implementation in the chat of the design, the agent suggests a new chat and waits. To stay, say `implement it here`.

The agent can create another worktree, with a local branch, for the implementation. It merges the code back into the branch of the design. The pull request starts from the branch of the design, after `df-docs/` is removed.

Before you open the pull request, remove `df-docs/`. It is better not to keep old design documents: they describe what you wanted before the code existed.

## Use another design directory

Run [`/df:df-setup`](#dfdf-setup-choose-the-design-directory), or name the directory in the command, or when the agent asks:

```text
/df:df-design in design-notes. todo.py needs a command that deletes a task.
```

A directory under version control keeps the history of the design. It can be in another repository.

The agent remembers the choice in `~/.duck-flamingo/projects.md`, with one line for each project, also for the ones that use `df-docs/`:

```text
/Users/me/work/shop: df-docs
/Users/me/work/blog: /Users/me/designs/blog
```

A directory inside the repository is a relative path, so that it is valid in every worktree. A directory outside the repository is an absolute path.

From the next design on, the agent does not ask for the directory again. To change it, run `/df:df-setup` or edit the line.

## David's design tools

The project in the examples is again `todo.py`.

### `/ddt:skills-audit`: audit the text that agents read

Use it when `AGENTS.md`, the rules, and the skills of your repository have grown, and you do not know what still helps.

```text
/ddt:skills-audit
```

To audit only a part, name the files or the directories: `/ddt:skills-audit docs/architecture`. The skill then changes and deletes text only there.

The first time in a repository, the agent shows this disclaimer, and changes nothing until you agree:

> - I delete text from the instructions, the skills, and the documents of this repository. I work on a new branch, so you can review each deletion in the diff.
> - I add the directory `.skills-audit/` to the repository, under git. It holds what the next audit needs.
> - At the end, I can measure the remaining text with an ablation. It starts agent sessions that cost money. Before that, I show you the estimated cost and ask you again.

After you answer `ok`, the agent classifies each claim. In the example, `AGENTS.md` has these three:

| Claim in `AGENTS.md` | Class | What happens |
|---|---|---|
| "`load()` reads the tasks from `tasks.json`" | Repeats the code | The agent deletes it |
| "`todo.py` imports only the standard library" | A machine can enforce it | A unit test now checks the imports. The agent sees it fail with a wrong import, and then deletes the claim |
| "Keep the output short, because people read it on a phone" | Needs judgment | It stays for the ablation |

#### The ablation

The ablation says if the remaining text helps. Agents do the same task with all the text, with only the text about the domain, and with almost none. Probe tests and a separate judge model give points to each result. The larger set of text stays only if its median is at least 2 points out of 10 higher.

Before the first session, the agent shows the tasks, the rule, the number of sessions, and the estimated cost, and waits:

```text
Task: "A task can have a due date, and the late ones are red."
Rule: the larger set of text stays only if its median is at least 2 points higher.
Sessions: up to 9 on sonnet, medium effort, the model of your evals, and up to 9 replies from opus as the judge.
Estimated cost: $2.90, from the list price. Maximum: $13.50.
Can I start the sessions?
```

If you say no, the text stays, and the next audit offers the ablation again.

#### Rules about security, data loss, or money

The skill never deletes one of these rules because of the scores: one or two tasks rarely meet the case that the rule prevents. It deletes the text only when a check covers the whole rule. When a check covers a part of it, the whole rule stays in the text, and the check is an addition.

A rule can then be both in the text and in a check, or in two texts. The report lists these duplicates, so that you decide which copy to remove:

```text
Never overwrite tasks.json when it cannot be read
  AGENTS.md:9                   the whole rule
  docs/architecture/data.md:21  the whole rule
  tests/test_todo.py:14         only a file that is not JSON. A file without read permission: only the text
```

Two copies of a rule can start to say different things, so it is better to keep one.

#### Run it again

The audit saves what it needs in `.skills-audit/`. The next audit looks only at the files that changed and at the new ones, with the same tasks and the same rule. If nothing changed, it says so and stops.

### `/ddt:implement-skills-eval`: add evals to a repository of skills

Use it once, in a repository that is a skill or a plugin with skills. An eval is a real session in which an agent uses the skill, with checks in code on the result.

```text
/ddt:implement-skills-eval
```

The agent looks for the skills and for evals that exist already. If the repository has none, it proposes three cases for each skill, and writes no file yet. In the example, the plugin `todo` has the skills `remind` and `clean-up`:

| Skill | Case | What the checks look at |
|---|---|---|
| `remind` | `remind-with-date` | The task has the date, and one commit contains only `tasks.md` |
| | `remind-no-date` | The reply asks for the date, and no file changed |
| | `remind-past-date` | The reply says that the date is in the past, and no file changed |
| `clean-up` | `clean-up-done` | The finished tasks are gone, and the open ones are still there |
| | `clean-up-nothing` | The reply says that there is nothing to remove, and no file changed |
| | `clean-up-asks` | The reply lists the tasks and asks before it deletes them |

```text
Model: sonnet, medium effort. I found no baseline in this repository, so this is my proposal.
Estimated cost: 6 sessions at about $0.15 each, $0.90 in total.
Are these cases right, and can I start the sessions?
```

After your answer, the agent writes the evals on a new branch, runs each case once, and reports the results. To have the files without the sessions, answer `ok, but do not start the sessions`.

A failure that comes from a skill is reported and not fixed. After the next change to a skill, run `python3 evals/run.py`: it runs only the cases of the skills that changed, and stops at a budget of $5 for each branch. `docs/EVALS.md`, which the skill adds to your repository, explains the process.

# How to use Duck Flamingo

The examples come from real test sessions. The project is `todo.py`, a small command-line task list.

Always type the full command name, with the `df:` prefix. Your agent can have its own `/design`, `/feedback`, or `/review`.

## `/df:design`: write the design

Pass a description, a transcript, or the path of a file with your notes.

```text
/df:design todo.py needs an export to CSV, so I can open my tasks in a spreadsheet. The columns are text and done. Tasks also need a due date.
```

The first time, the agent asks which directory to use and proposes `df-docs/`. After you answer, it writes and commits these files:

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

## `/df:feedback`: update the design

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
/df:feedback 0d516c7
```

The agent reports each point in the chat and updates the documents. The comments are gone, the answered questions leave `open-questions.md`, and `df-docs/csv-export.md` now contains:

```markdown
**Requirement.** `export` prints the CSV on the screen. With `--output`, it writes the CSV to a file.
```

The commit is `design: apply feedback 0d516c7`.

You do not have to commit your feedback first. Without a hash, the agent reads your uncommitted changes in the design directory. It commits them with the message `feedback` before it applies them, so that your comments stay in git.

## `/df:review`: check the design

```text
/df:review
```

The agent looks for two things: gaps where two implementers could build things that behave differently, and documents that contradict each other. It does not list possible errors or edge cases. Those are cheaper to find in running code.

In the example, a requirement in `csv-export.md` says that the due date is not exported, but the table below it still has a `due` column. The agent shows the contradiction and the text it would write, and changes no file. You choose:

| Your answer | What changes in `df-docs/` |
|---|---|
| Ok | The change goes into the document as a requirement. Here, the `due` row leaves the table |
| Accept the risk | The document says that the implementer chooses this part |
| Hand it off | The topic moves to a handoff file |

If the agent finds nothing, it says so and stops.

When the design has no open questions, no unconfirmed proposals, and at least four files besides `README.md` and `open-questions.md`, the agent suggests this command at the end of `/df:design` or `/df:feedback`, and you can ignore the suggestion.

## `/df:handoff`: take a topic out

Use handoff when you do not want to deal with a topic now. The topic can be a feature you asked for, or a problem that the agent found.

```text
/df:handoff the due date
```

The agent asks where to put the file and proposes `df-handoff/handoff-due-date.md`. You can name any other directory. After you answer:

- `df-handoff/handoff-due-date.md` contains all the requirements of the topic
- `df-docs/due-date.md` is gone, and `csv-export.md` no longer has the `due` column
- `df-docs/README.md` links the handoff directory

The agent does not raise the topic again, in this chat or in a new one.

### The handoff directory

A handoff file says what you want and why, if you gave a reason. It describes how to build it only in broad terms, because the code will have changed when someone resumes the topic.

Before the pull request, move the files to where your team tracks future work. There is no fixed rule: you can also leave the directory in the repository.

## `/df:duck-flamingo-mode`: stay in the cycle

The four commands above load these rules on their own. Use the mode when you want to talk about the design without typing a command each time.

```text
/df:duck-flamingo-mode todo.py needs a command that deletes a task.
```

The agent treats the request as input for the design. It writes `df-docs/task-deletion.md` and leaves `todo.py` as it is. The mode lasts until you ask for the implementation.

To combine it with another mode, such as `poteto-mode`, type `/df:duck-flamingo-mode` first. With two commands in one message, `claude -p` in Claude Code 2.1.355 loaded only the first one. Duck Flamingo then decides what the agent may write and when the implementation starts. The other mode applies to everything else.

## Start the implementation

When the design is ready, open a new chat and type:

```text
Implement the design in `df-docs/`.
```

A new chat saves context tokens, and the topics you handed off do not distract the agent.

Before you open the pull request, remove `df-docs/`. It is better not to keep old design documents: they describe what you wanted before the code existed.

## Use another design directory

Name the directory in the command, or when the agent asks:

```text
/df:design in design-notes. todo.py needs a command that deletes a task.
```

A directory under version control keeps the history of the design. It can be in another repository.

The agent remembers the choice in `~/.duck-flamingo/projects.md`, with one line per project:

```text
/Users/me/work/shop: /Users/me/designs/shop
```

To change the directory, name the new one in a command or edit the line. To go back to `df-docs/`, delete the line.

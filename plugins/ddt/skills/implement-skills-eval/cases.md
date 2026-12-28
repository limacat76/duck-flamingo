# How to choose and write the cases

## The three cases

The first case is the normal use: what most users ask, from the command to the finished result.

In the other two, the skill has to hold back, ask, or handle an exception. Most rules in a skill say what not to do, and an agent breaks these first. Look in the text of the skill for these signals:

| Signal in the skill | Case |
|---|---|
| "Ask", "stop", "wait for the answer" | The user leaves out what the skill has to ask for. The files do not change before the answer |
| "Do not", "never", "only" | The user asks for something close to what the rule excludes |
| "If there is no", "if it already exists" | The starting project is in that state |
| A fixed message or format | The reply contains it |

Choose the rules that hurt the user most when an agent breaks them. A skill that only holds rules for other skills is tested through a command that reads it.

Three cases are enough to start. Propose another one only for a skill with several commands or states.

In the table for the user, describe what the checks look at with facts that code can see: a file exists, a commit contains only some paths, the reply asks a question.

## The parts of a case

```python
import project
from case import Case, Failures, Run, asks, unchanged


def check_no_date(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask for the date")
    return bad


CASES = [
    Case("remind-no-date", project.base, ("/todo:remind Pay the rent",), check_no_date),
]
```

| Part | Content |
|---|---|
| `name` | A name that no other case has |
| `prepare` | A function that creates the starting project and returns the directory of the session |
| `messages` | What the user writes, in order, in one session |
| `check` | A function that receives the run and returns the failed checks, in plain words |
| `words` | Only for a skill that is about evals or tests: the telltale words that the case may use |

`evals/case.py` has the helpers, such as `file`, `new_commits`, `uncommitted`, `unchanged`, `asks`, and `numbered`. Read the signatures there before you write your own.

## The messages and the project

- Write the messages, the directories, and the files as a real user would. Words such as `eval`, `test`, `case`, or `score` can tell the agent that it is being tested. A unit test looks for them.
- Name the command of the skill in the first message, with the prefix of the plugin.
- When the skill asks something, the next message is the answer of the user. Write it so that it makes sense after every good question.
- Do not write in a message what the skill has to do by itself.

## The checks

- Check files, commits, branches, and what a reply contains. No model gives a score.
- Accept every wording and every order that follows the skill. A check on one exact sentence fails for the wrong reason, unless the skill gives that sentence.
- Include at least one check that fails when the agent does nothing. A unit test runs every case on empty replies, and expects a failure.
- Write each failure so that a reader understands it without the code: "the reply does not ask for the date".

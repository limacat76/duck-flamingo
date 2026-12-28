# The ablation

The script `scripts/ablation.py` starts the sessions, finds the leaks, asks the judge, and applies the prune rule. You choose the tasks, write the rubric, and divide the text into conditions.

## 1. Choose the tasks

Take one or two tasks from the git history or from the open issues. Choose work that is typical of the repository, and that an agent does in one session. Two different kinds of work are better than two similar ones.

A task that every agent does well measures nothing. A task counts only if the median without the text is at most 8 points out of 10, so prefer a task where a wrong solution looks right.

Write each task in `.skills-audit/tasks/<name>/`:

| File | Content |
|---|---|
| `request.md` | The request, as a user would write it. It does not name the rules that you want to measure |
| `rubric.md` | What the judge grades, with the points for each item. Each item is something that the judge can see in a diff |
| `task.json` | The points of the judge, the probe tests, and the commands whose output the judge sees |
| `probes/` | The files of the probe tests. The session never sees them |
| `start.patch` | Only for a task from the git history. It takes the finished change out of the current code |

```json
{
  "judge_points": 4,
  "probes": [
    {"name": "a task due today is not late", "command": ["python3", "{probes}/today.py"], "points": 3},
    {"name": "a finished task is never late", "command": ["python3", "{probes}/finished.py"], "points": 3}
  ],
  "artifacts": [["python3", "todo.py", "--help"]]
}
```

The points of the judge and of the probes add up to 10. A probe runs in the finished code, and passes when it exits with 0. Test the behavior, also in the cases that a hasty solution misses. Accept every correct solution. Run the probes on a correct solution and on the starting code: the first has to pass, and the second has to fail.

## 2. Write the rule

Write `.skills-audit/rule.json` with the harness where the user runs the skill, and the [baseline model](../implement-skills-eval/sessions.md#the-baseline-model):

```json
{
  "margin": 2, "max_c": 8, "runs": 3,
  "harness": "claude-code",
  "model": "sonnet", "effort": "medium",
  "judge": "opus", "judge_effort": "medium",
  "session_usd": 1.0, "judge_usd": 0.5, "turns": 60
}
```

`harness` is `claude-code` or `grok-build`. `session_usd` and `judge_usd` limit one session in Claude Code, and `turns` limits one in Grok Build. The rule drops the larger set of text, unless its median is at least 2 points higher. With two tasks, the larger set stays if it wins by 2 points in at least one, and loses by 2 points in none.

Do not change the tasks or the rule after the first session.

## 3. Write the conditions

The three conditions differ only in the text under test, which is what is left after step 2 of the audit:

| Condition | Text |
|---|---|
| A | All the current instructions, skills, and documents of the inventory |
| B | Only the instructions about the domain: the product, its terms, and its data |
| C | Only the minimal root instructions: one line that says what the repository is, the commands that build and test it, and the [protected rules](SKILL.md#protected-rules) |

C is part of B, and B is part of A. An instruction about how to work is in A only. The protected rules are in all three.

Write the files of each condition in `ddt-skills-audit/conditions/A/`, `B/`, and `C/`, with their paths from the root of the repository. The script takes the files of A out of the repository, and puts in the files of the condition. If `ddt-skills-audit/` does not exist, create it first, with a `.gitignore` that contains only the line `*`. The directory `ddt-skills-audit/conditions/` holds only copies. If it has files from an earlier audit, delete it first, by its literal path.

- Leave out the skills that the repository ships.
- When the user named files or directories, a file outside them is the same in all three conditions, so leave it out too. Put a file in the conditions only if it is in what the user named.
- When B and C are the same, write both. The script runs only one of them.

## 4. Ask for the yes

1. Commit `.skills-audit/tasks/` and `.skills-audit/rule.json`. The script refuses to start without this commit.
2. Read [sessions.md](../implement-skills-eval/sessions.md). Run `ablation.py plan`. If it has no saved sessions to calculate the cost from, it asks for `--session-cost`: calculate it as that file says.
3. Show the user the tasks, the prune rule, the models, the number of sessions, the estimated cost and its source, and the maximum cost. Two tasks need at most 18 sessions and 18 replies from the judge.
4. Ask, and stop. The user knows best if the tasks are typical.

## 5. Run

Run `ablation.py run --max-cost <usd>` with the maximum cost that the user agreed to. Give `--session-cost` again if `plan` needed it. The command can take an hour, so run it in the background.

After a usage limit or an API error, it starts no more sessions. Tell the user. The same command later runs only the missing ones, from the same commit, also when the repository has newer ones. Do not change the text, the tasks, or the rule before it is complete. The maximum covers what the interrupted sessions cost.

A session that reads a file outside its repository is not valid, and runs again once. After the second time, the script stops and names the file. The task sends agents out of the repository, so tell the user, and choose: replace the task and ask for a new yes, or go to the report without a result, with `record --declined`.

## 6. Read the scorecard

The script prints the three scores and the median of each task and condition, the probes that passed, the bytes, the cost, and which set stays.

- **A set fails the rule.** Delete its text in the step for the [report](SKILL.md#4-report), except the protected rules.
- **Inconclusive.** No task counts, because the agents did well without the text. The remaining text stays, and the report says so. The next audit needs harder tasks.
- **Files that no session opened.** The list leaves out the text that was only in the system prompt, such as `AGENTS.md`. A search over a directory does not count as opening its files. In the report, say which files a session opened and which ones the harness loaded by itself.
- **Failures that repeat.** Read the diffs in `ddt-skills-audit/`. When several sessions make the same error, write a test or a lint for it.

Do not run it again to get a better result. Do not keep a text that fails because it looks useful.

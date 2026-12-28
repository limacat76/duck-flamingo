# How to classify a claim

A claim is one statement that an agent can follow or believe. One sentence can hold two claims, and one file usually holds all three classes. Open the code before you decide: a claim that you did not check against the code is not classified.

## Repeats code or types

The agent finds the same fact in the code, the types, the configuration, or the output of `--help`, at the moment when it needs it.

| Claim | Where the fact already is |
|---|---|
| "`load()` returns the list of tasks" | The function |
| "The project uses Python 3.12 and ruff" | `pyproject.toml` |
| "The commands are `add`, `done`, and `list`" | The parser of the arguments |

Delete it. If the claim is wrong, the code is right: delete the claim, and name it in the report.

Keep the commands that build and test the project, even when they are in a configuration file. They are part of the minimal root instructions.

## A machine can enforce it

The claim says what the code must or must not contain, and a program can see it. Use the strongest check that the project already has the tools for:

| Check | Good for | Example |
|---|---|---|
| A type or a narrower API | A value that must not mix with another one, or a step that people forget | Only `save()` can write the file |
| A rule of the linter or the compiler | An import, a call, or a style that is not allowed | "Do not use `print` in `core/`" |
| A unit test | A relation between files, or a limit | "Each command has a page in `docs/`" |
| A step of the CI | What needs the whole repository, or a built artifact | "The package has no test files" |

- The message of the check says what to do instead. It replaces the text for the agent that breaks the rule.
- The check runs with the command that the project already uses. A check that nobody runs replaces nothing.
- The check covers the rule and nothing more. If the code already breaks the rule, name the places in the report. Do not change the behavior of the product.

## Needs judgment

A good agent could do the wrong thing without this claim, and no program can see the difference. Examples are a reason behind a design, a term of the domain, and when to ask the user.

Write it in as few words as possible, as an instruction and not as a story. The ablation then says if it helps. "Write clean code" changes nothing that an agent does: delete it.

## Protected rules

Find the rules about security, data loss, or money before you delete anything, in every file of the inventory. Search also for other copies of each one, in texts and in checks.

"Never delete the file of the tasks" is a rule about data loss, also when it is in a paragraph about style. When you are not sure, the rule is protected.

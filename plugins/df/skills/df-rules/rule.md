# The rules of a project

A rule remembers why a choice was made, or why not. A reviewer checks it in each pull request, also when the design is gone. This file says how a rule is written, and where it is.

## The three places

| Level | Directory | How long a rule stays there |
|---|---|---|
| `design` | `rules/` in the design directory | Until the design is removed |
| `shared` | `.duck-flamingo/rules/`, under git | Until the team deletes it |
| `personal` | `~/.duck-flamingo/rules/<project>/` | Until the user deletes it |

The script prints the real path of each directory. The environment variable `DUCK_FLAMINGO_HOME`, if it is set, gives another directory in place of `~/.duck-flamingo/`. When you say which file you wrote, give the real path.

**The personal level wins.** To change a shared rule only for themselves, the user has a file with the same name in the personal level. It contains only the fields that differ, and the other fields stay the same.

**A suspended rule** has the field `Active: no`. In the personal level, it is suspended only on this machine. In the shared level, it counts as a deleted rule.

## The file

Each rule is one file. The name has the code and a title: `SHOP-2-cache-two-terminals.md`.

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why not
Rule: every command of `todo.py` that shows the tasks shows the ones saved at that moment, also the ones added from another terminal.
Reason: with a cache, two terminals would show different lists.
Link: https://board.example.com/SHOP-118
Check: in `todo.py`, look at whether every command reads `tasks.json` again. Look for a file or a variable that keeps the list between two commands.
```

| Field | Content |
|---|---|
| Type | `why` if the reason supports a choice, `why not` if it explains a refusal, `discarded` if the refusal has no reason |
| Rule | Where it applies, and what has to stay true |
| Reason | The reasons of the user. Without one, leave the field out |
| Link | A web page or a ticket from the user. Without one, leave the field out |
| Check | Where the reviewer starts. You write it |
| Active | `no` if the rule is suspended. Otherwise, leave the field out |

- **Language.** Write everything in the language that `Rule-written-in` gives: the reminder in the first line, the names of the fields, their values, and the title. Without that line, use the language of the design, or of the chat if there is no design. Recognize the fields in any language.
- **Title.** Use the keywords that a person would search for. If the rule explains a refusal, the first one is the refused thing, such as `cache`.
- **Code.** The script adds the prefix of the project and the first free number.

## How to write a rule

- Name the context: which file, which command, or the whole program. A reader understands the rule without the design.
- Say which result the rule protects. The technique that gives this result today goes in the Check. "Every command shows the tasks saved at that moment" is a result. "The program reads the file again at every command" is a technique.
- Make the rule apply wherever the damage can happen again, also when the user talks about one place. If the user says that Gertie is color-blind while they talk about late tasks, the rule covers everything that the program shows with a color.
- The Check is specific and costs little: which file to read, what to look for, or which short command to run. The reviewer needs only the rule and the code. What needs a session of an agent is an eval, not a rule.
- Complete by yourself what the user left out and the design or the code already says, such as the name of a command. If more than one reading is left, ask, with the complete rule as your proposal.
- Look at whether the code of today already breaks the rule in other places. If it does, ask before you write the rule: show the wide rule, each place with its file and line, and a narrower version. The user decides how much code to change.
- Each rule makes the review slower and more expensive. Do not propose a rule for what a test or an eval of the project already checks. In a design, the reason stays there. If the user asks for that rule, write it, and name in the summary the test or the eval that already covers that case.

## A rule and an instruction

An instruction in `AGENTS.md` or `CLAUDE.md` and a rule about the same thing do not replace each other:

| Where | Who reads it | When | What it does |
|---|---|---|---|
| `AGENTS.md` | Who implements | Before the work | Says what to do |
| Rule | The reviewer | At the pull request | Finds out if it was not done |

When a rule comes from an instruction, leave the instruction where it is.

When you create a rule, decide if who implements also needs an instruction. If so, propose its text:

- In the design phase, propose it in the design, with a link to the rule. When the user accepts it, it becomes a requirement for the implementer, who writes it in the instruction file.
- Otherwise, propose it at the end of your summary, and write it only after the user agrees.

The instruction goes in the file that the project already has:

| The project has | Where the instruction goes |
|---|---|
| Only `AGENTS.md`, or only `CLAUDE.md` | In that file |
| Both, and `CLAUDE.md` contains only `@AGENTS.md` | In `AGENTS.md` |
| Both, and `CLAUDE.md` contains something else | Ask the user which one, together with the proposal |
| Neither | Propose to create `AGENTS.md` |

Do not propose it when the rule is only for the user, or when the file already says the same.

## The script

`<plugin>` is the directory two levels above this file. Write the absolute path in full, and not in a variable, because the permissions for commands do not recognize a variable.

| Command | What it does |
|---|---|
| `python3 <plugin>/scripts/rules.py list` | Lists the file names of the rules in all levels, and the numbers that two rules share |
| `python3 <plugin>/scripts/rules.py list --text` | Adds the text of each rule |
| `python3 <plugin>/scripts/rules.py add <title> --level <level>` | Writes a new rule. The text comes from standard input |
| `python3 <plugin>/scripts/rules.py delete <rule> --level <level>` | Deletes a rule from one level |
| `python3 <plugin>/scripts/rules.py move <rule> --from <level> --to <level>` | Moves a rule without a change in its text |
| `python3 <plugin>/scripts/rules.py setup` | Shows the settings, and if the rules and the review are on |

- `<rule>` is the file name, or the code if only one file has it.
- The script does not know the design directory. It is in `~/.duck-flamingo/projects.md`, on the line that starts with the `project` that `rules.py setup` prints. If that directory is not `df-docs/`, add `--design <directory>` to every command of `rules.py` and `grade.py`, or they do not see the design. Without a line, it is `df-docs/`.
- Pass the text of a rule with a quoted heredoc, so that quotes and backticks arrive as they are:

```bash
python3 <plugin>/scripts/rules.py add cache-two-terminals --level shared <<'RULE'
> For the reviewer of a pull request, ...

Type: why not
...
RULE
```

- To change a rule, edit its file. To change or suspend a shared rule only for the user, write the file with the same name in the personal directory, with only the fields that differ, and without the reminder. If that directory does not exist, run `rules.py setup --personal` first, which creates it.
- When a command fails, it prints one sentence and changes nothing. Report that sentence to the user.

When two branches used the same number, propose the next free number for the rule that arrived last. After the user agrees, add it again with the same text and delete the old file. If your environment has a tool for questions, use it here.

## Commits

- `.duck-flamingo/` in the repository: commit only the files that you changed there, as the project writes its commits, such as `rules: add SHOP-4`. Do not push.
- `~/.duck-flamingo/`: if it contains `.git`, commit there after each change of a rule or a setting. If it does not, there is nothing to commit.

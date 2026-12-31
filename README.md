<p align="center">
  <img src="assets/logo.svg" width="160" height="160" alt="Duck Flamingo logo">
</p>

# Duck Flamingo

This repository is the home of two plugins for Claude Code and Grok Build:

- **Duck Flamingo** (`df`), a design and feedback cycle. It is the subject of the next sections.
- **[David's design tools](#davids-design-tools)** (`ddt`), the skills that refactor and maintain your repo.

The two plugins work without each other. Install one or both.

Duck Flamingo runs a design and feedback cycle:
- you describe what you want
- the agent writes a short design
- you comment with your feedback on it and promote the proposals to requirements 
- the agent updates the design until it is ready to implement.

That's it!

The design is a set of Markdown files in `df-docs/`, at the root of your project. The agent writes no product code during the cycle. Before a pr you remove the `df-docs/` directory.

## Why

Duck Flamingo is a lean approach: reach a first mvp version of your code as soon as possible, then iterate on the design.

With coding agents, changing the system is cheap. A design does not have to foresee every error before there is code to run, test, and measure. You correct a wrong choice in the next pull request.

This makes it the opposite of three common practices:

- a full design up front
- a long interview, where the agent asks you one direct question after another
- specs that stay committed in the repository

The braindump asks questions too, but it is not an interview, because you can ignore every one of them.

Its practices are closer to those of [pstack](https://github.com/cursor/plugins/tree/main/pstack).

## Where it fits

Duck Flamingo replaces the interview about the requirements. It comes before your implementation process, such as the plan+TDD cycle of [obra/superpowers](https://github.com/obra/superpowers), or asking `poteto-mode` in pstack to implement your design.

## Remove the design before the pull request

`df-docs/` is a working design, not documentation. Remove it before you open the pull request, and do not keep old design documents, at least not inside your project. After the implementation of a pr or a feature, you can start fresh and let the architecture speak for itself. Git keeps the history of the design if you need it.

## Keep a few reasons, and check them

Some reasons matter also after the design is gone, such as "the accounting office imports this CSV every Monday". You can keep them as rules, and a reviewer checks each pull request against them. It helps when several people, or several agents, change the same code and do not know why it is that way.

A rule is short, remembers one reason, and is checked in every pull request. A design document says what to build now, and an eval measures how an agent behaves.

The review is off until you run `/df:df-rules-setup`, and each review starts sessions that count toward the limits of your plan. [docs/rules.md](docs/rules.md) explains how it works.

## Install in Claude Code

```text
/plugin marketplace add limacat76/duck-flamingo
/plugin install df@duck-flamingo
/plugin install ddt@duck-flamingo
```

## Install in Grok Build

```text
grok plugin install limacat76/duck-flamingo --trust
grok plugin install limacat76/duck-flamingo#plugins/ddt --trust
```

The first command installs `df`, and the second one installs `ddt`.

Without `--trust`, Grok shows the source and stops. After the install, start a new session.

The design cycle needs nothing else. The review of the pull requests needs Python 3.10 or later.

## Commands of Duck Flamingo

| Command | What it does |
|---|---|
| `/df:df-braindump` | Collects your ideas in a free chat, and asks questions that you can ignore |
| `/df:df-expand` | Suggests alternatives and details for a concept, and keeps only the ones you accept |
| `/df:df-design` | Turns your notes into requirements, proposals, and open questions |
| `/df:df-feedback` | Reads your comments and updates the design |
| `/df:df-suggest` | Writes several alternative designs, and asks you to choose one or to mix them |
| `/df:df-review` | Finds what the design leaves unspecified, or where it contradicts itself |
| `/df:df-handoff` | Saves a topic in a file for later, and takes it out of the design if it is there. It also works without a design, such as for a bug of `todo.py` that you find during other work |
| `/df:df-dive` | Opens a sub-design, on its own branch, for a part that the agent did not understand |
| `/df:df-float` | Merges a finished dive back into the branch it came from |
| `/df:df-mode` | Keeps the agent in the cycle for the whole chat |
| `/df:df-setup` | Chooses the design directory of the project, and remembers it |
| `/df:df-rules-setup` | Turns the rules and the review on or off, and configures them |
| `/df:df-rules` | Lists, creates, turns off, deletes, and moves the rules |
| `/df:df-grade` | Reviews your branch or a pull request against the rules and the design |

Where you start depends on what you know:

- If you do not know yet what you want, start with `/df:df-braindump`.
- If you have a concept and want alternatives and details, start with `/df:df-expand`.
- If you know what you want, start with `/df:df-design` and a description of it.
- If you know what you want and not which shape it should have, start with `/df:df-suggest`.

[docs/usage.md](docs/usage.md) shows each command with an example.

## David's design tools

| Command | What it does | When to use it |
|---|---|---|
| `/ddt:skills-audit` | Replaces the text that agents read with checks where it can, and measures which of the remaining text helps | When `AGENTS.md`, the rules, and the skills of your repository have grown, and you do not know what still helps. You can run it again |
| `/ddt:implement-skills-eval` | Adds evals to a repository of skills: three cases for each skill, and a runner that starts real sessions | Once, in a repository that is a skill or a plugin with skills |

### Before the first audit

`/ddt:skills-audit` deletes text. The first time in a repository, it shows this disclaimer and changes nothing until you agree:

> - I delete text from the instructions, the skills, and the documents of this repository. I work on a new branch, so you can review each deletion in the diff.
> - I add the directory `.skills-audit/` to the repository, under git. It holds what the next audit needs.
> - At the end, I can measure the remaining text with an ablation. It starts agent sessions that cost money. Before that, I show you the estimated cost and ask you again.

A rule about security, data loss, or money has more protection. The skill never deletes one because of the scores. When a check covers only a part of the rule, the rule stays in the text too, so it can then be both in the text and in a check. The report lists these duplicates, and you decide which copy to remove.

### What the sessions cost

Both commands can start agent sessions, which cost money or use the limits of your plan. The skill first does the research and the calculation: which sessions it needs, on which model, and what one of them costs. Then it gives you an estimate, and starts only after you say yes.

After that, the evals that agents run have a budget of $5 for each branch. It keeps them from using up a paid plan, such as Claude Pro, and leaving you without usage for other work.

## License

[MIT](LICENSE)

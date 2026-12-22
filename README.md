<p align="center">
  <img src="assets/logo.svg" width="160" height="160" alt="Duck Flamingo logo">
</p>

# Duck Flamingo

Duck Flamingo is a plugin for Claude Code and Grok Build. It runs a design and feedback cycle: you describe what you want, the agent writes a short design, you comment on it, and the agent updates it until it is ready to implement.

The design is a set of Markdown files in `/df-docs`, at the root of your project. The agent writes no product code during the cycle.

## Why

Duck Flamingo is a lean approach: reach a first version as soon as possible, then iterate on the design.

With coding agents, changing the system is cheap. A design does not have to foresee every error before there is code to run, test, and measure. You correct a wrong choice in the next pull request.

This makes it the opposite of three common practices:

- a full design up front
- a long interview, where the agent asks you one direct question after another
- specs that stay committed in the repository

Its practices are closer to those of [pstack](https://github.com/cursor/plugins/tree/main/pstack).

## Where it fits

Duck Flamingo replaces the interview about the requirements. It comes before your implementation process, such as the spec and TDD cycle of [obra/superpowers](https://github.com/obra/superpowers), or `poteto-mode` in pstack.

## Remove the design before the pull request

`/df-docs` is a working design, not documentation. Remove it before you open the pull request, and do not keep old design documents. After the implementation, you can start fresh and let the architecture speak for itself. Git keeps the history of the design if you need it.

## Install in Claude Code

```text
/plugin marketplace add limacat76/duck-flamingo
/plugin install duck-flamingo@duck-flamingo
```

## Install in Grok Build

```text
grok plugin install limacat76/duck-flamingo --trust
```

Without `--trust`, Grok shows the source and stops. After the install, start a new session.

## Commands

| Command | What it does |
|---|---|
| `/duck-flamingo:design` | Turns your notes into requirements, proposals, and open questions |
| `/duck-flamingo:feedback` | Reads your comments and updates the design |
| `/duck-flamingo:review` | Finds what the design leaves unspecified, or where it contradicts itself |
| `/duck-flamingo:handoff` | Takes a topic out of the design and saves it for later |
| `/duck-flamingo:duck-flamingo-mode` | Keeps the agent in the cycle for the whole chat |

Start with `/duck-flamingo:design` and a description of what you want. [docs/usage.md](docs/usage.md) shows each command with an example.

## License

[MIT](LICENSE)

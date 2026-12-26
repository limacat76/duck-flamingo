<p align="center">
  <img src="assets/logo.svg" width="160" height="160" alt="Duck Flamingo logo">
</p>

# Duck Flamingo

Duck Flamingo is a plugin for Claude Code and Grok Build.

It runs a design and feedback cycle:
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

## Install in Claude Code

```text
/plugin marketplace add limacat76/duck-flamingo
/plugin install df@duck-flamingo
```

## Install in Grok Build

```text
grok plugin install limacat76/duck-flamingo --trust
```

Without `--trust`, Grok shows the source and stops. After the install, start a new session.

## Commands

| Command | What it does |
|---|---|
| `/df:df-braindump` | Collects your ideas in a free chat, and asks questions that you can ignore |
| `/df:df-expand` | Suggests alternatives and details for a concept, and keeps only the ones you accept |
| `/df:df-design` | Turns your notes into requirements, proposals, and open questions |
| `/df:df-feedback` | Reads your comments and updates the design |
| `/df:df-review` | Finds what the design leaves unspecified, or where it contradicts itself |
| `/df:df-handoff` | Takes a topic out of the design and saves it for later |
| `/df:df-dive` | Opens a sub-design, on its own branch, for a part that the agent did not understand |
| `/df:df-float` | Merges a finished dive back into the branch it came from |
| `/df:df-mode` | Keeps the agent in the cycle for the whole chat |

Where you start depends on what you know:

- If you do not know yet what you want, start with `/df:df-braindump`.
- If you have a concept and want alternatives and details, start with `/df:df-expand`.
- If you know what you want, start with `/df:df-design` and a description of it.

[docs/usage.md](docs/usage.md) shows each command with an example.

## License

[MIT](LICENSE)

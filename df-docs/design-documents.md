# Design documents

## Location

**Requirement.** The default directory is `/df-docs` at the project root. The user can choose another directory.

**Requirement.** On first use, the agent asks which directory to use, proposes `/df-docs`, and waits for the answer. It does not ask when the user named the directory in the command, or when the directory already exists.

**Requirement.** The documentation recommends a directory under version control, so that the design keeps its history. It can be outside the target repository.

**Requirement.** Everything in that directory is the working design.

**Requirement.** Duck Flamingo writes only in that directory, and in the handoff directory for [handoff](handoff.md). The only other file it writes is the [user configuration](#user-configuration). It does not touch the SDR or ADR files of other providers, such as `obra/superpowers` or `mattpocock/skills`.

**Requirement.** At the first interaction with `/df-docs`, the agent reminds the user to remove it before the pull request. The top-level `README.md` of the directory says the same.

**Requirement.** When the directory is not under version control, the agent says so at the first run and suggests `git init`. Until then it updates the documents without a commit and leaves `FEEDBACK.md` in place.

## User configuration

**Requirement.** When the user chooses a directory other than `/df-docs`, the plugin remembers it for that project, at user level.

**Proposal.** The choice is stored in `~/.duck-flamingo/projects.md`, one line per project:

```text
/Users/me/work/shop: /Users/me/designs/shop
```

- The key is the root of the main checkout, so all worktrees of a repository share the same line.
- The agent writes the line when the user names the directory, and tells the user. There is no setup command.
- Each command looks for the directory in this order: the one named in the command, the line in the file, `/df-docs`.
- A project that uses `/df-docs` has no line.

DAVIDE: Ok

**Why.** The target repository stays clean. Claude Code and Grok Build read the same file. A plain file also works when the memory of the harness is off.

## Content

**Requirement.** The design is a snapshot of what an agent has to implement now. It contains no history and no future phases. Git is the history.

The agent checks its text for these signals before it commits:

| Signal | Example | Fix |
|---|---|---|
| History | "Until 1992 it was X, then it became Y" | Write only Y |
| Discarded choice | "We decided to discard X" | Delete it |
| Future phase | "We will build the pyramids in a second phase" | Delete it. If it matters, the user runs handoff |

**Requirement.** The documents separate What and Why from How. What and Why come from the user. The agent proposes the How when the user did not ask for a specific one.

**Requirement.** The documents are in the language of the existing design documents. A new design uses the language of the user's request, unless the user asks for another one.

## Tags

**Requirement.** Each point is marked with a tag.

| Tag | Meaning |
|---|---|
| **Requirement** | A point the user asked for or accepted |
| **Proposal** | A choice by the agent, still to confirm |
| **Why** | The reason for a requirement or a proposal |

**Requirement.** The agent writes the tags in the language of the documents, and understands them in other languages.

**Requirement.** These are the tags in the tested languages. In any other language the agent translates them and uses one translation per tag.

| English | Italian | Chinese | Japanese |
|---|---|---|---|
| Requirement | Requisito | 需求 | 要件 |
| Proposal | Proposta | 提案 | 提案 |
| Why | Perché | 原因 | 理由 |

**Requirement.** When the user accepts a proposal, it becomes a requirement. When the user rejects it, the proposal is deleted.

## Files

**Requirement.** The design is split into thematic files without duplicates.

**Requirement.** `README.md` links the files together.

**Requirement.** `open-questions.md` contains the open questions.

**Requirement.** `open-questions.md` has one question per item, each with the agent's proposal. A closed question leaves the file, and its answer goes into the thematic file as a requirement. When the answer raises a doubt, it becomes a new proposal or a new question.

**Requirement.** `README.md` tells the implementer what to do with the parts that are not specified: do not stop to ask the user, prove that the choice works or implement the simplest solution, and report each choice.

**Requirement.** `FEEDBACK.md` is temporary. Design deletes it after it applies the content.

**Requirement.** Feedback notes written inside the documents are temporary too. Design rewrites each one as a requirement, a proposal, or a specification block such as a table, and deletes the note.

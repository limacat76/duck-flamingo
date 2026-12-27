# Plugins

**Requirement.** One repository and one marketplace, `duck-flamingo`, hold both plugins. Each plugin has its own directory:

```text
.claude-plugin/marketplace.json
plugins/
  df/
    .claude-plugin/plugin.json
    skills/
  ddt/
    .claude-plugin/plugin.json
    skills/
      skills-audit/
      implement-skills-eval/
```

**Why.** An installed plugin contains only its own directory, so `df` does not carry the files of `ddt`.

**Requirement.** `marketplace.json` lists the two plugins, with the sources `./plugins/df` and `./plugins/ddt`. The names are the same as in each `plugin.json`.

**Requirement.** `df` has version 0.5.0, and `ddt` has version 0.1.0.

**Requirement.** The skill files of `df` have the same content as on `main`. Only their directory is different.

**Proposal.** The description of `ddt` is "David's design tools: skills that measure and prune the text that agents read." 

Can you make it simpler and more impactful? Something along the line "The house of the skills to refactor and mantain your repo."

**Requirement.** The description of the marketplace names both plugins.

## Grok Build

**Requirement.** `.grok-plugin/plugin.json` is at the root of the repository. It describes `df`, with version 0.5.0 and `"skills": ["./plugins/df/skills"]`.

**Why.** With this file, `grok plugin install limacat76/duck-flamingo --trust` installs `df`, and `grok plugin update df` keeps the skills of an existing installation. Without it, the installation finds no plugin, and the update leaves an installation without skills.

**Requirement.** Grok Build installs `ddt` with `grok plugin install limacat76/duck-flamingo#plugins/ddt --trust`. It reads `plugins/ddt/.claude-plugin/plugin.json`.

Add this command in the documentation.

## Checks

**Requirement.** A unit test checks the manifests:

- each directory in `plugins/` is in `marketplace.json` with the same name, and its source exists
- the version of `df` is the same in `plugins/df/.claude-plugin/plugin.json` and `.grok-plugin/plugin.json`
- the path in `.grok-plugin/plugin.json` exists

**Requirement.** Before the pull request, `claude plugin validate` passes on the root and on each plugin. In a temporary configuration directory, both plugins install in Claude Code and in Grok Build, and an installation of `df` 0.4.4 updates to 0.5.0.

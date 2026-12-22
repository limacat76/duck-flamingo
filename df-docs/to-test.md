# To test

Tests to run during the implementation.

## Model

**Requirement.** Use Sonnet and Haiku at medium effort

## Tags in other languages

**Requirement.** Test the tags in English, Italian, Chinese, and Japanese, with subagents.

**Requirement.** One subagent per language gets the skills and a small project, and runs design and then feedback. The command names the design directory, because a subagent cannot ask the user for it. The test passes when:

- the documents and the tags are in the language of the request
- each tag has one translation in all the files
- an accepted proposal becomes a requirement, and the feedback note is gone
- no source file changed

**Requirement.** One more subagent gets a design in Italian and feedback in English. The documents stay in Italian.

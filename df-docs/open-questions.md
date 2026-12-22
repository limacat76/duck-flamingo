# Open questions

One question per item, each with a proposal. Answer under the question, or write `ok` to accept the proposal.

## Handoff

1. How does a new session know which topics were handed off, so that it does not raise them again?

   The design documents cannot name the topic, because handoff removes it. The handoff file can be in any directory.

   Proposal: `README.md` in the design directory links the handoff directories, with no description of the topics. Every command reads the file names there before it raises a question.

DAVIDE: correct

2. Is `/df-handoff` also removed before the pull request?

   Proposal: no fixed rule. The agent reminds the user that the directory is there, and recommends moving the files to where the team tracks future work.

DAVIDE: correct

## Review

3. When the user accepts the risk of an underspecified part, where is that recorded?

   Without a record, the next review reports the same gap again.

   Proposal: a file `accepted-risks.md` in the design directory, one line per item. The implementer reads it and knows that the choice is free.

DAVIDE: a requirement would suffice. Not talking about love town is either a requirement or a handoff.

DAVIDE: new requirement, the README.md states "for not specified parts do not block on the user, either prove that it works or implement the simplest solution and report your choice." Reword this feedback appropriately.

## Design documents

4. When the user chooses a directory other than `/df-docs`, how do the next commands find it?

   Proposal: the user names it in the command. If the command names none and `/df-docs` does not exist, the agent asks. The plugin stores no configuration.

DAVIDE: store user level configuration per project or memory, look at how we have done in good-morning or how it does in matt-popcock/skills and make a proposal.

5. What happens when the design directory is not under version control?

   There is no commit, and deleting `FEEDBACK.md` loses it.

   Proposal: the agent says so at the first run and suggests `git init`. Until then it updates the documents and leaves `FEEDBACK.md` in place.

DAVIDE: seems reasonable

6. In which language does the plugin write the user's design documents?

   The skills are in English, but the user can write in another language.

   Proposal: the language of the existing design documents. For a new design, the language of the user's request, unless the user asks for another one.

DAVIDE: that's a good proposal, i mean requirement
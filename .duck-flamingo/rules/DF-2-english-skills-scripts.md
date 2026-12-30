> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: skills and scripts in `plugins/` must be in English. Another language appears only where it clarifies what a user can write, such as the translations of a tag.
Reason: an international user who mainly speaks English would find the text confusing.
Check: in the files of `plugins/` that the diff changes, look for text in another language. For each one, say what it clarifies.

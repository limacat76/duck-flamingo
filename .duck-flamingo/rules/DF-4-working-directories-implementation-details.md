> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: a directory that a skill in `plugins/` creates at the root of the checkout contains only files that the user can review. Files that are an implementation detail go in the hidden directory of the plugin, such as `.duck-flamingo/df-grade/`.
Reason: the directories at the root are for the user, who can review their text. An implementation detail among them is not for the user to review.
Check: in the skills and scripts that the diff changes, look for a new directory in the checkout. Say who reads its files, and if its place matches `docs/architecture/WORKING-DIRECTORIES.md`.

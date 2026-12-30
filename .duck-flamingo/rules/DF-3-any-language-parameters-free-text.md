> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: every skill in `plugins/` accepts any language. The skill translates the name of a parameter to the one it knows, such as `disattiva` to `deactivate`, and leaves free text as the user wrote it.
Reason: a Hungarian or an Indian must be able to use the skill too.
Check: in the scripts that the diff changes, look for lists of words of some languages, and for comparisons with text that the user wrote. In the skills that the diff changes, look for a parameter that works only with its English name.

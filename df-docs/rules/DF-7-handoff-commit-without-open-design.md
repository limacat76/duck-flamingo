> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why not
Rule: when the project has no open Duck Flamingo design, `/df:df-handoff` writes the handoff file and makes no commit. A design that is already implemented does not count as open.
Reason: a handoff can be only a note about a problem that an agent found, and a commit for each one would spam the project of the user for nothing.
Check: in `plugins/df/skills/df-handoff/SKILL.md`, look for a step that commits, and at whether it applies only with an open design. In `evals/df/df-handoff.py`, the cases without an open design expect no new commit.

Ti rispondo a questa perché su questa poggia se abbiamo condiviso il design.Non capisco perché di questa regola.
Il posto è sbagliato, una regola è solo per aiutare con la revisione della merge request. Questo la rallenta.
Inoltre:
/df-handoff da df-mode rimuove dal design requisiti e proposte
/df-handoff in chat codice cerca di scoprire se il design di /df-docs è già stato implementato o meno oppure se è una chat libera

df-mode assente -> non siamo in fase di design
df-mode presente e non ci sono commit successivi -> potremmo essere in fase di design
df-mode presente e ci sono commit successivi (e il codice del design sembra implementato) -> siamo dopo l'implementazione
df-mode presente e non ci sono commit successivi e si parla di qualcosa di fuori tema -> si chiede qualcosa che non è del design

Prova magari a fare un po' di roleplay e vedere se ci sono altri casi.
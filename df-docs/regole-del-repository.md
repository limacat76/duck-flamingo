# Le regole di questo repository

**Requisito.** Alla fine dell'implementazione, il repository di Duck Flamingo attiva la revisione nel [livello condiviso](livelli.md), con il prefisso `DF` e `Rule-written-in: English`.

**Requisito.** Le regole sono quattro, e valgono per ogni pull request. `DF-1` è [quella su `df-docs/`](revisione.md#la-prima-regola), `DF-2` e `DF-3` riguardano [le lingue](#le-regole-sulle-lingue), `DF-4` riguarda [le directory di lavoro](#la-regola-sulle-directory-di-lavoro).

## La prima revisione

**Requisito.** La prima pull request controllata con queste regole è quella di questo branch.

**Requisito.** Chi implementa scrive solo i file in `.duck-flamingo/`. Prima di togliere `df-docs/`, chiede all'utente di eseguire la revisione in una sessione nuova, con il plugin di questo branch, `opus` e [una directory temporanea](setup.md#unaltra-directory-al-posto-della-home) al posto di `~/.duck-flamingo/`:

```text
DUCK_FLAMINGO_HOME="$(mktemp -d)" claude --plugin-dir plugins/df
/df:df-grade con opus
```

**Perché.** La sessione di chi implementa ha caricato la versione del plugin che non ha ancora `/df:df-grade`.

## Le regole sulle lingue

`DF-2-english-skills-scripts.md`:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: skills and scripts in `plugins/` must be in English. Another language appears only where it clarifies what a user can write, such as the translations of a tag.
Reason: an international user who mainly speaks English would find the text confusing.
Check: in the files of `plugins/` that the diff changes, look for text in another language. For each one, say what it clarifies.
```

`DF-3-any-language-parameters-free-text.md`:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: every skill in `plugins/` accepts any language. The skill translates the name of a parameter to the one it knows, such as `disattiva` to `deactivate`, and leaves free text as the user wrote it.
Reason: a Hungarian or an Indian must be able to use the skill too.
Check: in the scripts that the diff changes, look for lists of words of some languages, and for comparisons with text that the user wrote. In the skills that the diff changes, look for a parameter that works only with its English name.
```

**Perché.** I test unitari controllano gli script di oggi. Le regole controllano anche uno script o una skill che arriva dopo.

## La regola sulle directory di lavoro

**Requisito.** Una quarta regola, `DF-4-working-directories-implementation-details.md`, protegge la distinzione di [`WORKING-DIRECTORIES.md`](eval-e-documentazione.md#documentazione):

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: a directory that a skill in `plugins/` creates at the root of the checkout contains only files that the user can review. Files that are an implementation detail go in the hidden directory of the plugin, such as `.duck-flamingo/df-grade/`.
Reason: the directories at the root are for the user, who can review their text. An implementation detail among them is not for the user to review.
Check: in the skills and scripts that the diff changes, look for a new directory in the checkout. Say who reads its files, and if its place matches `docs/architecture/WORKING-DIRECTORIES.md`.
```

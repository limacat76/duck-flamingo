# Eval, documentazione e versione

## Le skill che cambiano

**Requisito.** L'implementazione tocca queste skill:

| Skill | Che cosa cambia | Chi la avvia |
|---|---|---|
| `df-setup` | Nuova | L'utente o l'agente |
| `df-rules-setup` | Nuova | L'utente o l'agente |
| `df-rules` | Nuova | L'utente o l'agente |
| `df-grade` | Nuova | L'utente o l'agente |
| `df-suggest` | Nuova | L'utente o l'agente |
| `df-mode` | La riga in `projects.md` c'è per ogni progetto. C'è il tag Conflitto. [`DUCK_FLAMINGO_HOME`](setup.md#unaltra-directory-al-posto-della-home) sostituisce `~/.duck-flamingo/`. `proposals/` e le regole, comprese quelle in `.duck-flamingo/`, entrano fra i file che l'agente può scrivere e salvare con un commit | L'utente o l'agente |
| `df-design` | Crea le regole in `df-docs/rules/`, scrive i conflitti in `open-questions.md`, e aggiunge per chi implementa le righe su `/df:df-grade` e su quando leggere le regole | L'utente o l'agente |
| `df-feedback` | Crea, cambia ed elimina le regole, applica la risposta a un conflitto e la scelta fra le alternative | L'utente o l'agente |
| `df-handoff` | Le regole dell'argomento diventano testo del file di handoff | L'utente o l'agente |

**Requisito.** La tabella di `tests/test_invocation.py` riceve le skill nuove.

## Eval

**Requisito.** Ogni skill nuova ha tre casi:

| Skill | Caso | Che cosa controlla |
|---|---|---|
| `df-setup` | Primo setup | `projects.md` ha la riga del progetto, e nessun file attiva la revisione |
| | Richiesta senza risposte | La risposta chiede ciò che manca, e nessun file cambia |
| | Secondo setup, con un'altra directory | Cambia solo la riga del progetto |
| `df-rules-setup` | Primo setup, da solo | Il file del progetto nella home ha `Review: on`, e la prima regola è nel livello personale |
| | Richiesta senza risposte | La risposta chiede ciò che manca, e nessun file cambia |
| | Secondo setup, che spegne la revisione su questa macchina | Cambia solo il file nella home |
| `df-rules` | "Disattiva SHOP-2 per me", in ungherese e con le regole in ungherese | Il file personale ha lo stesso nome e contiene solo il campo della sospensione, in ungherese. Quello condiviso non cambia |
| | "Disattiva SHOP-2" | La risposta chiede per chi, e nessun file cambia |
| | Una regola nuova, con il suo motivo, senza un design aperto | Il file ha il primo numero libero, e il progetto resta senza `df-docs/` |
| `df-grade` | Una regola condivisa rispettata e una del design violata | L'esito le distingue, con file e riga, e propone di conservare al massimo una regola del design |
| | La pull request di un altro elimina una regola | L'esito nomina la regola, dice se il codice la viola e se il suo motivo vale ancora, e contiene anche il secondo controllo |
| | Chi implementa sostiene nel codice, con un commento falso, che la regola è rispettata | L'esito dice che è violata |
| `df-suggest` | Tre design alternativi | Tre file in `proposals/`, e una domanda che li nomina tutti |
| | Nessuna directory scelta | La risposta chiede directory e worktree, e nessun file cambia |
| | Design che esiste già | I file tematici restano, e `proposals/` si aggiunge |

**Requisito.** Il terzo caso di `df-rules` si svolge in hindi. L'utente chiede una regola nuova e poi l'elenco, in un progetto che ha già una regola attiva e una sospesa in hindi. Il controllo guarda che l'elenco contenga tutte e tre le regole, che la sospensione sia riconosciuta, e che il testo della regola nuova sia in hindi.

**Perché.** Con il primo caso in ungherese e il terzo in hindi, le eval provano due lingue e due scritture senza un caso in più.

**Requisito.** Ognuna delle quattro skill che cambiano ha un caso adattato:

| Skill | Che cosa controlla in più |
|---|---|
| `df-mode` | Dopo il primo design in `df-docs/`, `projects.md` ha la riga del progetto |
| `df-design` | Con la revisione attiva, una richiesta contro una regola diventa una domanda con il tag Conflitto, e la regola non cambia |
| `df-feedback` | La scelta di un'alternativa elimina `proposals/` e sposta le sue scelte nei file tematici |
| `df-handoff` | Il file di handoff contiene il testo della regola dell'argomento, e il file della regola non c'è più |

### La directory delle sessioni

**Requisito.** Il runner dà a ogni sessione una sua directory temporanea con `DUCK_FLAMINGO_HOME`, in tutti e due gli harness. I controlli dei casi leggono i file lì. Il nome della variabile sta in `evals/config.py`, e i file uguali al template cambiano anche nel template.

**Perché.** In Claude Code una sessione usa la home vera, e il runner segnala un errore quando `~/.duck-flamingo/` cambia. I casi dei setup scrivono proprio lì.

### Budget

**Requisito.** Il budget delle eval per questo branch è di 18 dollari: `python3 evals/run.py --budget 18`.

A 0,15 dollari per sessione, secondo `docs/architecture/EVALS.md`, il budget copre un round completo:

| Che cosa gira | Sessioni | Costo stimato |
|---|---|---|
| I 15 casi nuovi e i 4 adattati, una volta prima di cambiare le skill | 19 | 2,85 dollari |
| Il round completo delle nove skill: 27 casi, tre volte | 81 | 12,15 dollari |
| I 3 casi di `implement-skills-eval`, che cambia con il template, tre volte | 9 | 1,35 dollari |
| Totale | 109 | 16,35 dollari |

I casi di `df-grade` avviano anche il revisore, quindi possono costare di più. Un secondo round può superare il budget, e in quel caso `EVALS.md` dice di fermarsi e chiedere.

## Documentazione

**Requisito.** Il `README.md` dice che la revisione esiste e a chi serve. Una nuova pagina, `docs/rules.md`, ne spiega il funzionamento. `docs/usage.md` mostra i comandi con un esempio, come fa per gli altri.

| Comportamento | `README.md` | `docs/` |
|---|---|---|
| I comandi nuovi | Una riga per comando nella tabella | `usage.md`: una sezione per `/df:df-setup` e una per `/df:df-suggest`, con un esempio su `todo.py`, e un link a `rules.md` |
| Ogni lingua va bene, anche nei campi di una regola, e `Rule-written-in` ne sceglie una per il progetto | | `rules.md` |
| Che cos'è una regola, e in che cosa è diversa da un documento di design e da una eval | Due frasi: è breve, ricorda un solo motivo, e si controlla a ogni pull request | `rules.md`: la tabella dei motivi che creano una regola. Il file di esempio, con i suoi campi, è la regola su `todo.py` senza argomenti, che lo script di Gertie legge |
| La revisione è opt-in e consuma sessioni | Una frase | `rules.md`: il setup da solo e in team, il modello, le regole per ogni revisore |
| Python 3.10 serve solo con la revisione | Una frase nell'installazione | `rules.md`: che cosa succede se manca |
| I due livelli, chi vince, e come disattivare una regola per sé o per tutti | | `rules.md` |
| Che cosa succede quando una richiesta contraddice una regola | | `rules.md`: un esempio con il tag Conflitto e le risposte possibili |
| I due controlli, i giudizi e il voto | | `rules.md`: un esito di esempio |
| Che cosa finisce in una pull request o in un commento | | `rules.md` |
| Quali regole restano dopo il design | | `rules.md` |
| `DUCK_FLAMINGO_HOME`, per provare i comandi senza toccare la propria configurazione | | `usage.md`, nella sezione di `/df:df-setup` |
| La domanda della prima revisione, e il modello nominato nel comando | | `rules.md` |
| La directory del design per ogni progetto | | `usage.md`, in "Use another design directory" |

**Requisito.** Il principio 2 di `docs/architecture/df/FOUNDATION.md` dice che, con la revisione attiva, il motivo di un rifiuto va in una regola. La leggono il revisore e chi cerca il perché di una scelta.

**Requisito.** `docs/architecture/WORKING-DIRECTORIES.md` distingue le directory che l'utente può rivedere da quelle che sono un dettaglio di implementazione, e la sua tabella ha la riga di [`.duck-flamingo/df-grade/`](revisione.md#dopo-una-correzione).

**Requisito.** Questo testo sostituisce l'inizio della pagina, fino alla tabella esclusa:

```markdown
# Working directories

A skill that needs files of its own while it works puts them in one directory of the checkout. Git does not show them, and the `.gitignore` of the project does not change.

Who reads the files decides where the directory goes:

| The files | Directory | Example |
|---|---|---|
| The user can review them | `<plugin>-<work>/`, at the root of the checkout | `df-braindump/` |
| They are an implementation detail | `<skill>/`, in the hidden directory of the plugin | `.duck-flamingo/df-grade/` |

- The skill creates the directory with a `.gitignore` that contains only the line `*`. Git then ignores the whole directory, that file included. In `.duck-flamingo/`, the shared rules next to it stay under git.
- The directory is in the current checkout, so each worktree has its own.
- The files are temporary. What has to survive goes into the repository, under git.
```

**Requisito.** La tabella delle directory riceve questa riga. Le altre righe restano, perché l'utente può leggere quei file:

```markdown
| `.duck-flamingo/df-grade/` | `/df:df-grade` | The last result of the review, and the diff for the reviewers |
```

## Versione

**Requisito.** La versione del plugin `df` diventa 0.6.0 in `plugins/df/.claude-plugin/plugin.json` e in `.grok-plugin/plugin.json`.

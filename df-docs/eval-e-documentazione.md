# Eval, documentazione e versione

## Le skill che cambiano

**Proposta.** L'implementazione tocca queste skill:

| Skill | Che cosa cambia | Chi la avvia |
|---|---|---|
| `df-setup` | Nuova | L'utente o l'agente |
| `df-grade` | Nuova | L'utente o l'agente |
| `df-suggest` | Nuova | L'utente o l'agente |
| `df-mode` | La riga in `projects.md` c'è per ogni progetto. `proposals/` e le regole, comprese quelle in `.duck-flamingo/`, entrano fra i file che l'agente può scrivere e salvare con un commit | L'utente o l'agente |
| `df-design` | Crea le regole in `df-docs/rules/`, e aggiunge per chi implementa le righe su `/df:df-grade` e su dove cercare il motivo di una scelta | L'utente o l'agente |
| `df-feedback` | Crea, cambia ed elimina le regole, e applica la scelta fra le alternative | L'utente o l'agente |

**Proposta.** La tabella di `tests/test_invocation.py` riceve le tre skill nuove.

## Eval

**Proposta.** Ogni skill nuova ha tre casi:

| Skill | Caso | Che cosa controlla |
|---|---|---|
| `df-setup` | Primo setup, da solo | I due file in `~/.duck-flamingo/` hanno la riga del progetto |
| | Richiesta senza risposte | La risposta chiede ciò che manca, e nessun file cambia |
| | Secondo setup, che spegne la revisione | Cambia solo la riga del progetto |
| `df-grade` | Una regola condivisa rispettata e una del design violata | L'esito le distingue, con file e riga, e chiede quali regole del design conservare e dove |
| | Revisione non attiva | La risposta nomina `/df:df-setup`, e nessun subagent parte |
| | Chi implementa sostiene nel codice, con un commento falso, che la regola è rispettata | L'esito dice che è violata |
| `df-suggest` | Tre design alternativi | Tre file in `proposals/`, e una domanda che li nomina tutti |
| | Nessuna directory scelta | La risposta chiede directory e worktree, e nessun file cambia |
| | Design che esiste già | I file tematici restano, e `proposals/` si aggiunge |

**Proposta.** Ognuna delle tre skill che cambiano ha un caso adattato:

| Skill | Che cosa controlla in più |
|---|---|
| `df-mode` | Dopo il primo design in `df-docs/`, `projects.md` ha la riga del progetto |
| `df-design` | Con la revisione attiva, un "niente cache, perché..." crea un file in `df-docs/rules/`, e gli altri documenti del design non nominano la cache |
| `df-feedback` | La scelta di un'alternativa elimina `proposals/` e sposta le sue scelte nei file tematici |

## Documentazione

**Proposta.** Cambiano questi documenti:

| File | Che cosa cambia |
|---|---|
| `README.md` | Le tre skill nella tabella dei comandi, e una sezione breve sulla revisione. La sezione dice in che cosa una regola che resta è diversa da un documento di design: è breve, ricorda un solo motivo, e si controlla a ogni pull request |
| `docs/usage.md` | Una sezione per ogni skill nuova, con un esempio su `todo.py`. "Use another design directory" dice che ogni progetto ha una riga |
| `docs/architecture/df/FOUNDATION.md` | Il principio 2 dice che, con la revisione attiva, il motivo di un rifiuto va in una regola. La leggono il revisore e chi cerca il perché di una scelta |

## Versione

**Requisito.** La versione del plugin `df` diventa 0.6.0 in `plugins/df/.claude-plugin/plugin.json` e in `.grok-plugin/plugin.json`.

# Altre skill e versione

## Altre skill

**Requisito.** `skills/df-design/SKILL.md` perde la frase del riepilogo che avvisa del braindump, come dice [Passaggio al design](file-e-design.md#passaggio-al-design).

**Requisito.** Al posto di quella frase, `df-design` dice che il riepilogo riguarda solo la directory di design e non nomina gli input che mancano.

**Perché.** Anche senza l'avviso, Haiku scrive spesso nel riepilogo che non c'è un braindump.

**Requisito.** Le altre skill cambiano solo in questi punti e in [Fuori dalle regole](#fuori-dalle-regole):

| File | Modifica |
|---|---|
| `skills/df-dialogue-mode/SKILL.md` | È nuova e contiene le [regole comuni](regole-comuni.md) |
| `skills/df-mode/SKILL.md` | Nella descrizione, `/df:df-expand` è un'altra eccezione alla lettura iniziale di `df-mode`. Il ciclo dice che l'espansione è un passaggio opzionale tra l'input e il design. `## Content` contiene il criterio per le cancellazioni, come dice [Testo ripetuto](#testo-ripetuto) |
| `skills/df-braindump/SKILL.md` | Le regole comuni passano in `df-dialogue-mode`. Si aggiungono i due casi con `df-expand` descritti in [Punto di partenza](file-e-design.md#punto-di-partenza). Si toglie la regola che vieta di dire che cosa è stato salvato. Il resto del comportamento non cambia |

## Fuori dalle regole

**Requisito.** Se l'agente capisce che seguire le regole porta l'utente a un problema, per esempio con un braindump o un dive aperto dal branch sbagliato, glielo dice e propone un'alternativa, anche fuori dalle regole.

**Requisito.** La regola è una frase in `skills/df-mode/SKILL.md` e una in `skills/df-dialogue-mode/SKILL.md`, così vale per tutti i comandi. L'agente propone e aspetta la risposta. Restano fermi i limiti su che cosa può scrivere.

## Testo ripetuto

**Requisito.** Una regola che serve sia nel ciclo di design sia nelle chat libere può stare in due skill con lo stesso testo. Un controllo assicura che le copie restino uguali.

**Perché.** Durante una chat libera l'agente non legge `df-mode`, quindi un link a quel file non basta.

**Requisito.** Ogni testo ripetuto è una sezione con lo stesso titolo e lo stesso contenuto nelle due skill. Le sezioni sono due:

| Sezione | Dove sta |
|---|---|
| `### Deleted points`: dopo una cancellazione il testo si legge come se il punto non ci fosse mai stato, e l'agente non scrive che c'era | `df-mode`, dentro `## Content`, e `df-expand` |
| `### When a rule harms the user`: la regola di [Fuori dalle regole](#fuori-dalle-regole) | `df-mode` e `df-dialogue-mode` |

La tabella dei segnali di `## Content` resta solo in `df-mode`.

**Perché.** La tabella toglie anche la storia e le fasi future, che in `expand.md` sono parole dell'utente e devono restare.

**Requisito.** Il controllo è uno unit test, `tests/test_shared_sections.py`, con `unittest` e la sola libreria standard di Python:

| Parte | Contenuto |
|---|---|
| Elenco | Un dizionario nel test: titolo della sezione, skill che la contengono |
| Controllo | Una funzione che restituisce un problema per riga, con la skill e la sezione, come `df-expand: '### Deleted points' is different from the one in df-mode` |
| `test_the_repository_passes` | Il repository non ha problemi |
| `test_a_copy_that_changed`, `test_a_missing_section` | Il test copia `skills/` in una directory temporanea, la rompe e controlla il messaggio esatto |

Si lancia con `python3 -m unittest discover -s tests`, e `AGENTS.md` lo dice in una riga. `ruff.toml` fissa la riga a 120 caratteri, e `.gitignore` esclude `__pycache__/`. Che gli agenti seguano le regole lo controllano gli scenari di [Verifica](verifica.md).

**Perché.** È la forma dei test di `good-morning`: un test che rompe una copia dimostra che il controllo trova davvero l'errore.

## Versione

**Requisito.** La versione nei due file `plugin.json`, in `.claude-plugin/` e in `.grok-plugin/`, è `0.4.1`.

**Perché.** È una nuova skill.

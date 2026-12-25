# Altre skill, documentazione e versione

## Altre skill

**Proposta.** Le skill esistenti cambiano solo in questi punti:

| File | Modifica |
|---|---|
| `skills/df-mode/SKILL.md` | Nella descrizione, `/df:df-expand` è un'altra eccezione alla lettura iniziale di `df-mode`. Nel ciclo, può venire prima del passo 1, da solo o dopo un braindump |
| `skills/df-design/SKILL.md` | Legge `expand.md` come dice [Passaggio al design](file-e-design.md#passaggio-al-design). La descrizione nomina l'espansione tra gli input |

Come detto in f-e-d, non mi piace.

| `skills/df-braindump/SKILL.md` | Si chiude anche con `/df:df-expand`. Non apre un worktree se nel checkout c'è `df-expand/` |

**Proposta.** `skills/df-expand/SKILL.md` contiene tutte le sue regole e non rimanda a `df-braindump`. Rimanda a `worktree.md`, `df-mode` e `df-design`.

**Perché.** Le regole del braindump per la voce e per le tre domande contraddicono quelle dell'espansione, e un agente che legge entrambe le può mescolare.

Sensibile. A meno che non ci siano delle cose a fattor comune.

## Documentazione

**Requisito.** La tabella dei comandi in `README.md` ha una riga per `/df:df-expand`, dopo `/df:df-braindump`. La frase sotto la tabella dice quando cominciare da ciascuno:

| Situazione dell'utente | Comando |
|---|---|
| Non sa ancora che cosa vuole | `/df:df-braindump` |
| Ha un concetto e vuole alternative e dettagli | `/df:df-expand` |
| Sa che cosa vuole | `/df:df-design` |

**Requisito.** `docs/usage.md` ha una sezione per `/df:df-expand` dopo quella del braindump, con un esempio su `todo.py` preso da una sessione vera.

## Versione

**Requisito.** La versione nei due file `plugin.json`, in `.claude-plugin/` e in `.grok-plugin/`, è `0.4.1`.

**Perché.** È una nuova skill.

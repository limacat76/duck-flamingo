# Altre skill, documentazione e versione

## Altre skill

**Requisito.** `skills/df-design/SKILL.md` perde la frase del riepilogo che avvisa del braindump, come dice [Passaggio al design](file-e-design.md#passaggio-al-design).

**Requisito.** Le altre skill cambiano solo in questi punti:

| File | Modifica |
|---|---|
| `skills/df-mode/dialogue.md` | File nuovo con le [regole comuni](regole-comuni.md) |
| `skills/df-mode/SKILL.md` | Nella descrizione, `/df:df-expand` è un'altra eccezione alla lettura iniziale di `df-mode`. Il ciclo dice che l'espansione è un passaggio opzionale tra l'input e il design |

Scusa, se braindup ed expand non nominano df-mode, e df-design e df-feedback non nominao dialogue.md? Non è meglio mettere df-dialogue-mode/SKILL.md direttamente e ignorare l'incrocio fra skill?

| `skills/df-braindump/SKILL.md` | Le regole comuni passano in `dialogue.md`. Si aggiungono i due casi con `df-expand` descritti in [Punto di partenza](file-e-design.md#punto-di-partenza). Il resto del comportamento non cambia |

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

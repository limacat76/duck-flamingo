# Altre skill e versione

## Altre skill

**Requisito.** `skills/df-design/SKILL.md` perde la frase del riepilogo che avvisa del braindump, come dice [Passaggio al design](file-e-design.md#passaggio-al-design).

**Requisito.** Al posto di quella frase, `df-design` dice che il riepilogo riguarda solo la directory di design e non nomina gli input che mancano.

**Perché.** Anche senza l'avviso, Haiku scrive spesso nel riepilogo che non c'è un braindump.

**Requisito.** Le altre skill cambiano solo in questi punti e in [Fuori dalle regole](#fuori-dalle-regole):

| File | Modifica |
|---|---|
| Il file delle [regole comuni](regole-comuni.md) | È nuovo |
| `skills/df-mode/SKILL.md` | Nella descrizione, `/df:df-expand` è un'altra eccezione alla lettura iniziale di `df-mode`. Il ciclo dice che l'espansione è un passaggio opzionale tra l'input e il design |
| `skills/df-braindump/SKILL.md` | Le regole comuni passano nel loro file. Si aggiungono i due casi con `df-expand` descritti in [Punto di partenza](file-e-design.md#punto-di-partenza). Il resto del comportamento non cambia |

## Fuori dalle regole

**Requisito.** Se l'agente capisce che seguire le regole porta l'utente a un problema, per esempio con un braindump o un dive aperto dal branch sbagliato, glielo dice e propone un'alternativa, anche fuori dalle regole.

**Requisito.** La regola è una frase in `skills/df-mode/SKILL.md` e una nelle [regole comuni](regole-comuni.md), così vale per tutti i comandi. L'agente propone e aspetta la risposta. Restano fermi i limiti su che cosa può scrivere.

## Versione

**Requisito.** La versione nei due file `plugin.json`, in `.claude-plugin/` e in `.grok-plugin/`, è `0.4.1`.

**Perché.** È una nuova skill.

# Domande aperte

## Che cosa fa `/df:df-design` in una chat nuova, se nel checkout c'è un'espansione non chiusa?

Nella chat dell'espansione è `df-expand` a chiudere e a passare `expand.md` al design. In una chat nuova quelle regole non sono caricate, quindi `df-design` conosce l'espansione solo se la sua skill la nomina.

**Proposta.** `df-design` non nomina l'espansione. Per chiuderla da una chat nuova, l'utente scrive `/df:df-expand scrivi il design`, che mostra il riepilogo, cancella `suggestions.md` e passa al design. `docs/usage.md` lo spiega. Il rischio è che chi lancia direttamente `/df:df-design` ottenga un design senza le idee dell'espansione. L'alternativa è una sola frase in `df-design`, che dice di leggere `df-expand/expand.md` se esiste.

Sì, e suggestions.md può avere un frontmatter che spiega di non usarlo per design. Possiamo testarlo con questo design e pianificare della documentazione a riguardo?
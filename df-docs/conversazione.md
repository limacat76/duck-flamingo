# Conversazione

**Requisito.** Una nuova skill, `skills/df-expand/SKILL.md`, serve a iterare su un concetto da espandere prima di finalizzarne il design.

**Requisito.** La skill imita `/df:df-braindump` nella forma: una chat libera, che l'utente guida. Le [regole comuni](regole-comuni.md) valgono per entrambe.

## Suggerimenti

**Requisito.** L'agente suggerisce alternative o dettagli.

**Requisito.** Ogni risposta reagisce al messaggio in una o due frasi e poi dà al massimo tre suggerimenti. Un suggerimento è di uno di questi tipi:

| Tipo | Che cosa contiene |
|---|---|
| Alternative | Due o tre modi di realizzare un punto, con il compromesso di ciascuno e quello che l'agente consiglia |
| Dettaglio | Un comportamento che il concetto non dice ancora, con il valore che l'agente consiglia e il motivo |

**Perché.** L'utente reagisce a una proposta concreta invece di dover trovare da solo la risposta.

**Requisito.** L'agente parte dal punto che l'utente ha appena toccato. Le alternative vengono prima dei dettagli che dipendono da quella scelta.

**Requisito.** I suggerimenti sono numerati, e la numerazione continua per tutta l'espansione. Le alternative hanno una lettera. L'utente può rispondere `4b, il 5 no, il 6 fai tu`.

**Requisito.** L'agente può fare una domanda aperta al posto di un suggerimento solo quando la risposta la conosce soltanto l'utente, per esempio chi userà il prodotto. Conta nei tre.

**Requisito.** L'agente non ripete un suggerimento ignorato o rifiutato, a meno che l'utente torni su quel punto. Per i rifiuti si basa solo sulla chat, perché [non restano sul disco](file-e-design.md#rifiuti).

**Requisito.** Se l'agente non ha niente di utile da suggerire, lo dice in una frase e non riempie la risposta. Non propone di passare al design: decide l'utente.

**Requisito.** Se l'utente chiede a che punto è il concetto, l'agente lo riassume in chat: che cosa è deciso e che cosa è lasciato all'agente.

## Testo

**Requisito.** La skill è pensata per l'uso testuale.

**Requisito.** Le risposte possono contenere tabelle, codice, percorsi e link, quando aiutano a confrontare. Restano brevi: un suggerimento si legge senza aprire altri file. La lingua è quella del messaggio dell'utente.

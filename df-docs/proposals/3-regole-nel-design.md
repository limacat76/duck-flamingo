# 3. Regole nel design

> Non implementare questo file. È un'alternativa, e la scelta è in [`open-questions.md`](../open-questions.md#1-quale-delle-cinque-alternative).

Le regole vivono quanto il design. Dopo la revisione, il motivo che serve ancora passa nel codice, e il resto rimane nella storia di git.

**Proposta.** Le regole stanno in `df-docs/rules/`. Nascono con il design, valgono per il suo branch, e vengono rimosse insieme a `df-docs/`. Una dive usa la directory delle regole del design principale.

**Proposta.** La configurazione sta solo nella home.

**Proposta.** La revisione gira prima della rimozione di `df-docs/`. Per ogni regola, l'esito propone anche dove conservare il motivo:

| Regola | Dove va il motivo |
|---|---|
| Un vincolo che una macchina può controllare | Un test o un tipo |
| Una strada scartata che tornerà in mente a chi legge il codice | Un commento di due righe nel punto esatto |
| Il resto | Il messaggio di commit |

**Proposta.** L'utente conferma le destinazioni in un solo messaggio. Le scrive l'agente che implementa, nello stesso branch.

## Consumer: una persona, piano da 20 dollari

- La revisione valuta solo le regole di questo design, quindi il consumo resta piccolo e prevedibile.
- Il repository riceve solo test, commenti e messaggi di commit.

## Corporate: un team

- I colleghi vedono le regole sul branch del design, e il voto nella descrizione della pull request.
- Un test difende il vincolo per tutti, anche per chi non usa Duck Flamingo.

## Limiti

- Il design successivo parte senza regole. Una strada scartata è protetta solo se è diventata un test o un commento.
- Una regola che l'utente vuole per tutti i design, come "nessuna dipendenza nuova", non ha un posto.

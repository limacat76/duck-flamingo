# Domande aperte

## 1. Quale delle cinque alternative?

Scegline una e lascia le altre, oppure fai un misto. Puoi rispondere "la 2", oppure "la 3, con i livelli della 4".

| | [1. Solo macchina locale](proposals/1-solo-macchina-locale.md) | [2. Regole nel progetto](proposals/2-regole-nel-progetto.md) | [3. Regole nel design](proposals/3-regole-nel-design.md) | [4. Due livelli](proposals/4-due-livelli.md) | [5. Revisione in pipeline](proposals/5-revisione-in-pipeline.md) |
|---|---|---|---|---|---|
| Dove stanno le regole | Home | Repository | `df-docs/` | Home e repository | Repository |
| Quanto durano | Finché l'utente le elimina | Finché il team le elimina | Fino alla pull request | Finché l'utente o il team le elimina | Finché il team le elimina |
| Dove gira la revisione | In locale | In locale | In locale | In locale | Nella CI |
| Consumer, piano da 20 dollari | Buona | Discreta | Ottima | Buona | Scarsa |
| Corporate, in team | Scarsa | Buona | Buona | Ottima | Ottima |
| Consumo di una revisione | Cresce con le regole | Cresce con le regole | Solo le regole del design | Cresce con le regole | Cresce con le regole |
| Lavoro per costruirla | Poco | Medio | Poco | Molto | Molto |

**Proposta.** Un misto: la 3, con un pezzo della 4. Le regole nascono in `df-docs/rules/` e finiscono con il design. Dopo la revisione, l'utente può tenerne qualcuna per i design successivi, e il setup dice dove: nella home per chi lavora da solo, in `.duck-flamingo/rules/` per un team.

**Perché.** Una regola dura solo se l'utente lo decide, quindi il consumo resta basso e poche regole possono invecchiare. Le regole tenute sono quelle che il setup attiva, sospende e personalizza.

## 2. Chi decide se le regole che durano stanno solo sulla macchina locale o nel progetto?

La domanda vale per le alternative 1, 2 e 4, e per il misto.

**Proposta.** L'utente, una volta per progetto, nel setup. Il setup propone la home a chi lavora da solo o contribuisce a un repository di altri, e il progetto a un team.

## 3. Se le regole vivono nel progetto, chi attiva la revisione?

Un file nel repository può attivarla per tutti, oppure ogni persona la attiva nella propria home.

**Proposta.** Il repository la attiva per tutti, e ognuno può spegnerla sulla propria macchina. Al primo `/df:df-grade` in un progetto clonato, l'agente chiede solo il modello del revisore.

## 4. Che cosa succede a un motivo riservato, se le regole vivono nel progetto?

Un perché può contenere il nome di un cliente o un dato interno, e il repository lo mostra a chi vi accede.

**Proposta.** L'agente segnala nel riassunto le regole che sembrano contenere dati riservati, prima di qualsiasi push. Se l'utente conferma, il motivo resta nella home e il progetto riceve solo la regola.

## 5. Una regola violata ferma la pull request?

**Proposta.** No, avvisa. L'esito entra nella descrizione della pull request, e la decisione resta a chi la apre. Solo l'alternativa 5 permette al team di renderlo obbligatorio.

## 6. Quanto possono costare le eval di questo branch?

Le skill nuove o cambiate sono sei. A circa 1,30 dollari per skill, secondo `docs/architecture/EVALS.md`, un round completo costa circa 7,80 dollari. Il budget è di 5 dollari per branch. I casi di `df-grade` avviano anche il revisore, quindi possono costare di più.

**Proposta.** Alza il budget di questo branch a 12 dollari, che coprono un round completo e un secondo round per tre skill.

# Domande aperte

## 1. Quale delle cinque alternative?

5 in handoff

Per adesso terrei la 4 come main driver, con le specifiche di 1 e 2 per i dettagli relativi ai livelli. Per i livelli: 1 è maggiore di 2 perché implica un override, tanto mi aspetto che sia chi fa submit del progetto esegua le sue regole e che chi legge la pr lo faccia al contrario 2>1.

Per quanto riguarda 3: le regole SOPRAVVIVONO al design. Cioè, mi piace l'idea che vengano scritte da df-design (la forma deve essere uguale), ma non vedo ancora il meccanismo che porta un why o un why-not a diventare parte del progetto a lungo termine. O lo fa l'agente implementatore come cosa prima di cancellare df-docs (e allora regoletta nel README.md) con grading + richiesta all'utente di quali conservare (e dove). 

Come prima regola codifichiamo "df-docs è cancellato prima della merge request" :D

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

Le regole di why e why not devono essere delle regole poche, semplici che ricordano perché è stata fatta una certa scelta o perché no e controllano alle pull request successive cosa è stato fatto.

Serve per ricordare a un agente implementatore casi come:
- "Perché non abbiamo implementato la cache dell'autenticazione a due fattori con endpoint pubblici?"
- "Viola la direttiva SARCAVOLO-2"

La revisione in pipeline è desiderabile ma non ho il budget per testarla ora e mantenerla, quindi va in handoff.

**Perché.** Una regola dura solo se l'utente lo decide, quindi il consumo resta basso e poche regole possono invecchiare. Le regole tenute sono quelle che il setup attiva, sospende e personalizza.

## 2. Chi decide se le regole che durano stanno solo sulla macchina locale o nel progetto?

La domanda vale per le alternative 1, 2 e 4, e per il misto.

**Proposta.** L'utente, una volta per progetto, nel setup. Il setup propone la home a chi lavora da solo o contribuisce a un repository di altri, e il progetto a un team.

## 3. Se le regole vivono nel progetto, chi attiva la revisione?

Un file nel repository può attivarla per tutti, oppure ogni persona la attiva nella propria home.

**Proposta.** Il repository la attiva per tutti, e ognuno può spegnerla sulla propria macchina. Al primo `/df:df-grade` in un progetto clonato, l'agente chiede solo il modello del revisore.

Sì e inoltre chiede se l'utente vuole continuare, quale modello. Progetti serissimi: usano la CI. Progetti semi-seri: il revisore esegue /df:df-grade

## 4. Che cosa succede a un motivo riservato, se le regole vivono nel progetto?

Un perché può contenere il nome di un cliente o un dato interno, e il repository lo mostra a chi vi accede.

**Proposta.** L'agente segnala nel riassunto le regole che sembrano contenere dati riservati, prima di qualsiasi push. Se l'utente conferma, il motivo resta nella home e il progetto riceve solo la regola.

Bello il sistema motivo-why separati. Potrebbe anche avere un link web o a un ticket su una board di progetto.
Questo vale comunque solo sulle regole nuove, se un utente ha rimesso il dato in why con un commit a mano con la violazione vuol dire che ha preso la sua clearance oppure che ci mette il proprio popò,

## 5. Una regola violata ferma la pull request?

**Proposta.** No, avvisa. L'esito entra nella descrizione della pull request, e la decisione resta a chi la apre. 

**Perché.** Solo l'alternativa 5 permette al team di renderlo obbligatorio.

Esatto.
Ah nota una cosa: non tutti i why hanno bisogno di diventare perché.

## 6. Quanto possono costare le eval di questo branch?

Le skill nuove o cambiate sono sei. A circa 1,30 dollari per skill, secondo `docs/architecture/EVALS.md`, un round completo costa circa 7,80 dollari. Il budget è di 5 dollari per branch. I casi di `df-grade` avviano anche il revisore, quindi possono costare di più.

**Proposta.** Alza il budget di questo branch a 12 dollari, che coprono un round completo e un secondo round per tre skill.

Mantieni questa domanda e questa riga per adesso, rivediamo i calcoli verso la fine del design perché secondo me stai facendo calcoli troppo conservativi.
# Domande aperte

## 1. Con quali comandi si gestiscono le regole?

Fuori dal setup, l'utente crea, attiva, disattiva, elimina e sposta le regole. I comandi possono avere due forme:

| | Un comando solo | Un comando per operazione |
|---|---|---|
| Come si scrive | `/df:df-rules deactivate SHOP-2` | `/df:df-rules-deactivate SHOP-2`, e allo stesso modo `-create`, `-activate` e `-delete` |
| Senza argomenti | Elenca le regole dei due livelli | Ogni comando chiede quale regola |
| Skill nuove | 1 | 4 |
| Un round completo di eval | Circa 1,30 dollari | Circa 5,20 dollari |
| Nel menu dei comandi | Una voce | Quattro voci, ognuna con il nome di ciò che fa |

**Proposta.** Un comando solo, `/df:df-rules`. L'agente lo avvia anche quando l'utente lo chiede in parole sue, come "disattiva SHOP-2 per me".

**Perché.** Le operazioni lavorano sugli stessi file con le stesse domande, e ogni skill in più aggiunge la sua descrizione al contesto di ogni sessione.

## 2. Quanto possono costare le eval di questo branch?

Le skill nuove o cambiate sono nove, oppure dodici con un comando per ogni operazione sulle regole. A circa 1,30 dollari per skill, secondo `docs/architecture/EVALS.md`, un round completo costa circa 11,70 dollari, oppure 15,60. Il budget è di 5 dollari per branch. I casi di `df-grade` avviano anche il revisore, quindi possono costare di più.

**Proposta.** Alza il budget di questo branch a 16 dollari, che coprono un round completo di nove skill e un secondo round per tre skill.

La stima può essere troppo alta, quindi va rifatta verso la fine del design, prima di decidere.

# Domande aperte

## Nome del comando di ritorno

Quale nome con la `f` ha la skill che chiude un dive?

**Proposta.** `/df:df-float`: dopo il tuffo, l'anatra torna a galla. Alternative: `df-fold`, che descrive il branch ripiegato su quello di origine, e `df-fly`.

## Dove restano i file del dive

Che cosa succede ai file del dive dopo il ritorno?

| Opzione | A favore | Contro |
|---|---|---|
| `df-design` li unisce al design superiore | Un solo livello da leggere | L'agente riscrive, e può perdere, proprio il dettaglio che mancava |
| Restano nella sottodirectory, con `resolved` nel `README.md` | Lo stato è esplicito | Non dice se è chiuso il design o anche il codice, e può non essere aggiornato |
| Restano nella sottodirectory, senza stato | Niente da riscrivere o aggiornare | L'albero cresce finché esiste la directory di design |

**Proposta.** Restano nella sottodirectory, senza stato. Le domande aperte dicono che cosa manca nel design, e il codice dice che cosa è implementato. La riga `Branch` indica solo i dive in corso.

**Perché.** In una prova con Sonnet e Haiku, due sessioni per modello e per opzione, tutte e 12 hanno letto il sotto-design e corretto le rampe. La prova aveva un solo dive piccolo, e nell'opzione unita il testo era copiato senza riscriverlo.

## Domande del braindump da salvare

Delle dieci domande di ogni giro, quali entrano nel file?

**Proposta.** Solo le tre date all'utente. Le altre sette servono a scegliere, e l'agente le prepara di nuovo al giro dopo se sono ancora importanti.

**Perché.** Con dieci domande per giro, dopo cinque giri il file può averne cinquanta, e quelle aperte passano tutte al design.

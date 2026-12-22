# Agenti per liste Commander

Un supervisore analizza la lista rispetto all'obiettivo, assegna le ricerche, controlla i risultati e propone cambi verificati.

| Agente | Compito |
|---|---|
| `mtg-supervisor` | diagnosi, incarichi, controllo, tagli, rapporto |
| `mtg-scryfall` | carte per funzione (testo, tag, costo, prezzo) |
| `mtg-edhrec` | carte per uso reale (lift, synergy, average deck, temi) |
| `mtg-tagger` | compiti di ogni carta e condizioni che servono perché funzioni |
| `mtg-math` | simulazione: quanto spesso funziona ogni carta, in che turno si completa il piano |
| `mtg-avversario` | critico indipendente: vede solo lista e obiettivo e cerca come batterla |

Le regole di partenza (8-9 fonti di pesca, terre, ramp…) stanno in `mtg/regole.md`: puoi modificarle. Prima di ogni analisi il supervisore le mette alla prova sul mazzo, le adatta motivando e ti chiede dove c'è un dubbio.

Il supervisore aggiorna `mtg/report/<nome>.md` a ogni fase e motiva il numero di carte di ogni categoria. `mtg/report.py check` boccia il report se manca una carta, una fase o un ragionamento; `export` produce il testo per Archidekt.

Le critiche integrali finiscono in `mtg/critiche/`. In caso di conflitto il supervisore segue questo ordine: vincoli, pericolosità, resistenza, costruzione, popolarità.

## Come nascono le percentuali

Il tagger non scrive percentuali. Scrive condizioni, per esempio "serve un'altra creatura in gioco". `mtg/sim.py` gioca 10.000 partite e conta quante volte la condizione è vera per ciò che la lista ha davvero pescato e giocato. Cambiando la lista cambiano le percentuali di tutte le carte collegate. L'unico numero stimato è `opp`, cioè quanto spesso gli avversari permettono l'effetto, e il simulatore mostra cosa succede se è sbagliato del 20%.

Il modello gioca da solo: non simula avversari, permanenti distrutti, costi alternativi o X. Serve a confrontare due versioni della stessa lista, non a prevedere il turno di vittoria reale.

## Uso

In una sessione Claude Code aperta su questa repo:

```
/mtg-lista
Comandante: ...
Obiettivo: ...
Vincoli: budget, bracket, carte intoccabili (facoltativi)
<lista>
```

Oppure da terminale: `claude --agent mtg-supervisor`.

Le liste validate finiscono in `mtg/liste/`. Formati letti: Moxfield, Archidekt, MTGO/Arena, testo semplice.

## Script

Gli agenti usano `mtg/deck.py` (analisi e verifica), `mtg/scryfall.py`, `mtg/edhrec.py`, `mtg/tags.py` (condizioni) e `mtg/sim.py` (simulazione). Python 3 su Linux o macOS, nessuna dipendenza. Legalità, identità di colore, copie e conteggio sono controllati dal codice, non dal modello.

Test: `python3 mtg/tests/test_deck.py` e `python3 mtg/tests/test_sim.py`

## Note

- Servono gli host `api.scryfall.com` e `json.edhrec.com`.
- I JSON di EDHREC sono quelli usati dal sito, non un'API documentata: possono cambiare. In quel caso gli script danno errore invece di risultati vuoti.
- Risposte in cache per 24 ore in `.cache/`, massimo circa 2 richieste al secondo.

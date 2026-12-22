# Agenti per liste Commander

Un supervisore analizza la lista rispetto all'obiettivo, assegna le ricerche, controlla i risultati e propone cambi verificati.

| Agente | Compito |
|---|---|
| `mtg-supervisor` | diagnosi, incarichi, controllo, tagli, rapporto |
| `mtg-scryfall` | carte per funzione (testo, tag, costo, prezzo) |
| `mtg-edhrec` | carte per uso reale (lift, synergy, average deck, temi) |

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

Gli agenti usano `mtg/deck.py` (analisi e verifica), `mtg/scryfall.py` e `mtg/edhrec.py`. Python 3 su Linux o macOS, nessuna dipendenza. Legalità, identità di colore, copie e conteggio sono controllati dal codice, non dal modello.

Test: `python3 mtg/tests/test_deck.py`

## Note

- Servono gli host `api.scryfall.com` e `json.edhrec.com`.
- I JSON di EDHREC sono quelli usati dal sito, non un'API documentata: possono cambiare. In quel caso gli script danno errore invece di risultati vuoti.
- Risposte in cache per 24 ore in `.cache/`, massimo circa 2 richieste al secondo.

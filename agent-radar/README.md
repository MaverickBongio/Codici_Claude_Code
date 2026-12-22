# Agent Radar

Una UI locale per gli agenti di Claude Code, valida per ogni progetto senza copiare nulla.

- **Connessioni**: linea piena se la chiamata è avvenuta (con il numero), tratteggiata se è solo scritta nelle regole.
- **Chiamate**: quando, da chi, per quale tua richiesta, con quale incarico. Gli agenti annidati stanno sotto chi li ha chiamati.
- **Regole**: descrizione, strumenti, modello, istruzioni complete, `CLAUDE.md`.
- **Dettaglio di ogni chiamata**: prompt, risposta, strumenti usati, errori, durata, token.
- **Controlli**: agenti inesistenti citati, nomi doppi, deleghe che non possono funzionare.

## Installazione

Una volta sola, vale per tutti i progetti:

```
/plugin marketplace add MaverickBongio/Codici_Claude_Code
/plugin install agent-radar@codici-claude
```

Poi, in qualunque progetto: `/agent-radar:radar`. Finché il plugin non è sul branch principale, il primo comando non lo trova.

Senza plugin: `python3 agent-radar/radar.py --project <cartella> --open`. Serve solo Python 3.9 o più recente.

Il menu in alto passa da un progetto all'altro. La pagina si aggiorna ogni 2 secondi.

## Pagina statica

`/agent-radar:radar export` (o `--export file.html`) crea un file unico da aprire ovunque. Nelle sessioni cloud è l'unica via, perché localhost non è raggiungibile. **Contiene in chiaro prompt e risposte**: rileggilo prima di condividerlo.

## Come funziona

Nessun hook e nessuna modifica ai progetti: legge i transcript che Claude Code salva già in `~/.claude/projects`. Per questo mostra anche le chiamate fatte prima dell'installazione. Il server ascolta solo su `127.0.0.1` e non manda dati in rete.

## Limiti

- Il formato dei transcript non è documentato come stabile: un aggiornamento di Claude Code può richiedere una correzione.
- Claude Code cancella i transcript dopo 30 giorni (`cleanupPeriodDays`).
- Vede solo i transcript della macchina su cui gira. Le sessioni cloud restano nel loro container: per conservarle serve l'export prima che si chiuda.
- Legge le 50 sessioni più recenti: `--sessions` cambia il numero.
- Gli agenti integrati (Explore, Plan…) non hanno un file di regole leggibile.
- "Interrotto" è una deduzione: nessuna risposta finale e nessuna scrittura da 5 minuti.
- Una linea tratteggiata nasce anche dal solo nome dell'agente citato nel testo.

Test: `python3 agent-radar/tests/test_radar.py`
